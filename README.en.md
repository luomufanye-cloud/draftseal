**[中文](README.md) | English**

# DraftSeal

**An open-source Agent Skill and MCP toolkit for CAD drafting, revision, and delivery review.**

DraftSeal brings reference redraws, scoped edits, geometry verification, and independent review into one CAD workflow. Work with native DWGs in desktop AutoCAD over MCP, or generate, revise, and inspect editable DXFs offline.

[Install and try it](#quick-start) · [Verification records](#verification-you-can-reproduce) · [Editable drawings](README.md#原创行业参考图展示6-张) · [Delivery review](references/customer-delivery.md) · [QQ group **1106423166**](#community-and-feedback)

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="CAD plan of a guest room and bathroom with openings and levels" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft drawing with a section and tolerances" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

Editable drawings: [Guest room plan DXF](examples/learning-interior-bedroom.dxf) · [Transmission shaft DXF](examples/learning-mechanical-shaft.dxf)

## Core capabilities

| Workflow | What DraftSeal does |
| --- | --- |
| **Edit native DWGs across AutoCAD windows** | Each dedicated MCP session binds to an AutoCAD instance and uses that instance's document token. Separate instances can run in parallel. Writes within one instance queue. [Multi-window workflow](references/cad-task-coordination.md) |
| **Revise a specific opening in an existing DXF** | Opening edits and shared drawing sets are staged and checked before the working file is updated. Opening edits compare out-of-scope entity snapshots and reject the write if any of those entities change. [Revision and drawing sets](references/shared-project-atlas.md) |
| **Tie the review to the delivered file** | A separate reviewer uses the original brief, references, and candidate files to check dimensions, native entities, and the rendered drawing. The review is tied to the final file's SHA-256, so a later revision needs its own evidence. [Independent delivery review](references/customer-delivery.md) |
| **Apply discipline-specific drawing checks** | The project indexes 29 industry drawing profiles, 13 discipline configurations, 98 verified standards references, and 7 additional discipline references. Each task still requires checking the applicable jurisdiction, edition, and clauses. [Industry delivery index](references/industry-delivery-index.md) |

## Verification you can reproduce

- **Two AutoCAD 2024 instances on Windows.** Two MCP sessions wrote 12 lines and 12 circles and read back handles, endpoints, centers, and radii. A document token from the other instance was rejected. [Test environment and results](references/release-validation-1.0.md#活动-autocad)
- **Scoped DXF revision.** A public two-room fixture widens opening `M2` from **900 mm to 1000 mm** at the same output path. The test compares snapshots of the other openings, exterior wall, and room. A separate regression rejects a change outside the edit scope. [Input fixture](examples/two-room.json) · [Regression tests](https://github.com/luomufanye-cloud/draftseal/blob/main/tests/test_drawing.py)
- **DWG save and reopen.** The native verification script creates a test drawing through one MCP session, saves and reopens the DWG, and checks entities, arcs, and native dimensions by handle. [Verification procedure](references/native-validation.md) · [Script](scripts/verify_native.py)

Native DWG workflows require Windows, a licensed AutoCAD installation, and a persistent MCP session. Offline DXF checks run separately. See [capabilities.yaml](capabilities.yaml) for the tested scope and requirements of each capability.

Previously named Luomu CAD. Stable release **1.0.0**. [Changelog](CHANGELOG.md) · [Agent documentation](llms.txt)

## Quick Start

### 1. Install into an Agent Skills Directory

Download the [DraftSeal 1.0.0 release package](https://github.com/luomufanye-cloud/draftseal/releases/download/v1.0.0/luomu-cad-1.0.0-source.zip) (existing release archive filename `luomu-cad-1.0.0-source.zip` is preserved) or use the Node.js installer (Node.js 18+ and Git):

```sh
npx github:luomufanye-cloud/draftseal --target codex
# Claude Code
npx github:luomufanye-cloud/draftseal --target claude
```

Choose `claude`, `codex`, `cursor`, `codebuddy`, `agents`, or `all` with `--target`. Use `--dry-run` to preview the installation. The installer uses the `luomu-cad` skill directory and updates existing checkouts in place. The previous `npx github:luomufanye-cloud/luomu-cad` command also works.

If npm reports a Git error when resolving a `github:` URL, launch the installer from GitHub's HTTPS source archive.

```sh
npm exec --yes --package=https://codeload.github.com/luomufanye-cloud/draftseal/tar.gz/refs/heads/main -- draftseal --target claude
```

### 2. Verify Installation & Offline Generation

On **Windows** (PowerShell, from the repo/skill root):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run.ps1 -Action verify
```

On **Linux / macOS** (with `uv` installed):

```sh
uv sync --python 3.11 --locked --no-editable
uv run --no-sync python scripts/verify_install.py
```

Success criteria: exit code `0`, final JSON `ok=true`, and `artifact_hashes` / `dxf_readback` / `preview_file` all `PASS` (report saved to `runtime/verification/installation.json`; MCP snippet generated at `runtime/mcp-config.json`).

### 3. CLI Usage (Offline Tasks)

```sh
python scripts/preflight.py --mode offline
uv run --no-sync python scripts/entry.py health
uv run --no-sync python scripts/entry.py generate examples/two-room.json --job demo-001
```

See [examples/README.md](examples/README.md) for all 21 sample files and commands, and [references/INDEX.md](references/INDEX.md) for the full documentation map.

## Capabilities & Entry Points

| Need | MCP / Skill Entry |
| --- | --- |
| Room plans, finish plans, elevations, sections, multi-sheet atlas (DXF default; PDF on request) | `workbench_project` |
| Casework plans, front elevations, and side sections with shared dimensions | `workbench_casework` |
| Walls, openings, door swings, furniture/fixture blocks | `workbench_components` |
| Faithful 1:1 redraw preserving text, native dimensions, and title blocks | `workbench_redraw` |
| Vector PDF object/glyph/hatch intake for editable DXF rebuild | `workbench_pdf_inventory` |
| Geometry audit: zero-length entities, duplicates, self-intersections, dimension overrides | `workbench_audit` |
| Discipline routing and verified standards lookup | `workbench_industry` · `workbench_standards` |
| 3D solids (CadQuery STEP), IFC openings, FreeSewing garment patterns | `workbench_solid` |
| Live Windows AutoCAD read, mutate, native preview, and DWG save-as | `cad_*` |
| Construction details and engineering study cards | `workbench_technical` |
| Independent pre-delivery review over hash-locked originals | `workbench_review_prepare` · `workbench_review_start` · `workbench_review_status` (`workbench_review_agent` compat) |

The [A3 drawing gallery](README.md#原创行业参考图展示6-张) shows six discipline-specific examples with full-size previews and editable DXF files.

## Offline vs. Live AutoCAD Boundary

| Workflow | Requires AutoCAD? |
| --- | --- |
| Offline DXF generation, geometry QA, technical study cards | No |
| DXF source intake, block/dimension-chain inspection | No |
| Vector PDF extraction to editable DXF | No |
| 3D STEP / IFC / FreeSewing (with optional kernels) | No |
| Image reading & reference redraw | No |
| Offline DXF/DWG bridge (`workbench_dwg_bridge`, currently `blocked`) | No (requires user-installed LibreCAD CLI with `DWGSUPPORT`) |
| Live **DWG** read/write, native preview, DWG save-as | **Yes** — Windows + running licensed AutoCAD + persistent MCP session |

## Core Design Principles

- **Source of truth first**: Every capability's maturity (`verified`, `pilot`, `reference_only`, `blocked`), runtime requirements, limitations, and evidence paths live in [capabilities.yaml](capabilities.yaml). If prose conflicts with the registry, the registry wins.
- **Revise the working file in place**: Both offline DXF edits (`workbench_patch_opening`, `workbench_project`) and live AutoCAD edits (`cad_mutate`) modify in place. New copies (`new_copy=true`, `cad_save_as`) and PDF exports (`export_pdf=true`, `workbench_export_pdf`) require an explicit request.
- **Independent review gate**: Deliverables are inspected by `luomu-cad-reviewer` against hash-locked originals and read-back geometry (`workbench_review_prepare` → `workbench_review_start` → `workbench_review_status`, with `workbench_review_agent` kept for compatibility), followed by `workbench_delivery`. Tool exit status alone never counts as delivery acceptance.
- **Traceable industry isolation**: Covers **29 industry drawing profiles**, **13 discipline configurations**, **98 verified standard citations** (plus **7** industry-supplement standards), and **6 original A3 learning DXFs**. Standards metadata guides lookup and never replaces full-text review or engineering sign-off.

## Development & Regression Checks

```sh
uv sync --python 3.11 --locked --extra dev --no-editable
uv run --no-sync python -m pytest -q --cov=luomu_cad --cov-report=term-missing
uv run --no-sync python scripts/build_release.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Community and feedback

**QQ group: `1106423166`**. Search for the group number in QQ to join. Use it to discuss installation, DWG and DXF revision workflows, and reproduction results.

For reproducible issues, [open a GitHub issue](https://github.com/luomufanye-cloud/draftseal/issues/new) with your agent host, AutoCAD or Python version, the steps to reproduce, and a minimal example you can share.

## License & Attribution

Maintained by [luomufanye-cloud](https://github.com/luomufanye-cloud) under the [MIT License](LICENSE). Third-party dependency licenses and upstream attribution are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [DEPENDENCIES.md](DEPENDENCIES.md).

## Related Links

[中文 README](README.md) · [Skill Entry](SKILL.md) · [Capability Registry](capabilities.yaml) · [Examples Guide](examples/README.md) · [References Index](references/INDEX.md) · [MCP Usage](references/usage.md) · [Contributing](CONTRIBUTING.md)
