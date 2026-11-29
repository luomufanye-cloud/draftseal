"""Measure offline Luomu CAD tool calls through a persistent stdio MCP session."""

import argparse
import asyncio
import hashlib
import json
import os
import platform
import statistics
import sys
import sysconfig
import tempfile
import time
from datetime import timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from luomu_cad import __version__
from luomu_cad.cli import unpack


async def timed_call(session: ClientSession, tool: str, arguments: dict) -> tuple[float, dict]:
    started = time.perf_counter()
    response = await session.call_tool(tool, arguments)
    duration_ms = (time.perf_counter() - started) * 1000
    data = unpack(response)
    if response.isError or not isinstance(data, dict) or data.get("ok") is False:
        raise RuntimeError(f"{tool} failed during the benchmark: {data}")
    return duration_ms, data


async def measure(session: ClientSession, fixtures: list[Path], repeats: int) -> list[dict]:
    results = []
    for fixture_index, fixture in enumerate(fixtures):
        source = fixture.read_bytes()
        spec = json.loads(source.decode("utf-8-sig"))
        timings: dict[str, list[float]] = {"describe": [], "generate": [], "audit": []}
        for iteration in range(repeats + 1):
            describe_ms, _ = await timed_call(session, "cad_tool_schema", {"name": "workbench_generate"})
            generate_ms, generated = await timed_call(session, "workbench_generate", {
                "job_id": f"bench-{fixture_index}-{iteration}", "spec": spec,
            })
            audit_ms, audit = await timed_call(session, "workbench_audit", {
                "path": generated["artifacts"]["dxf"]["path"],
            })
            if iteration > 0:
                timings["describe"].append(describe_ms)
                timings["generate"].append(generate_ms)
                timings["audit"].append(audit_ms)
        results.append({
            "fixture": fixture.name,
            "sha256": hashlib.sha256(source).hexdigest(),
            "entities": sum(audit["entities"].values()),
            "median_ms": {name: round(statistics.median(values), 2) for name, values in timings.items()},
            "samples_ms": {name: [round(value, 2) for value in values] for name, values in timings.items()},
        })
    return results


async def run(fixtures: list[Path], repeats: int) -> dict:
    scratch = ROOT / "runtime"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bench-", dir=scratch) as workspace:
        env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTHONUTF8="1",
                   LUOMU_CAD_ROOT=workspace, LUOMU_CAD_LIVE_WRITES="0")
        parameters = StdioServerParameters(
            command=sys.executable, args=["-m", "luomu_cad.server"], env=env, cwd=str(ROOT),
        )
        with (Path(workspace) / "server.log").open("w", encoding="utf-8") as log:
            async with stdio_client(parameters, errlog=log) as (reader, writer):
                async with ClientSession(reader, writer, read_timeout_seconds=timedelta(seconds=240)) as session:
                    await session.initialize()
                    cases = await measure(session, fixtures, repeats)
    return {
        "luomu_cad": __version__,
        "platform": platform.system(),
        "architecture": platform.machine() or sysconfig.get_platform(),
        "python": platform.python_version(),
        "repeats": repeats,
        "cases": cases,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, action="append", help="plan JSON, repeat for multiple cases")
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    fixtures = args.spec or [ROOT / "examples" / "two-room.json"]
    print(json.dumps(asyncio.run(run(fixtures, args.repeats)), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
