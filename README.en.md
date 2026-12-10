**[中文](README.md) | English | [日本語](README.ja.md) | [한국어](README.ko.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Español](README.es.md)**

# DraftSeal

**From requirements to deliverable CAD drawings: AI drafts to each discipline's conventions and checks the work before it reaches you.**

[![GitHub Actions](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml/badge.svg)](https://github.com/luomufanye-cloud/draftseal/actions/workflows/checks.yml) [![MIT](https://img.shields.io/badge/License-MIT-blue)](LICENSE) [![Release](https://img.shields.io/github/v/release/luomufanye-cloud/draftseal)](https://github.com/luomufanye-cloud/draftseal/releases/latest)

<!-- TODO(demo): add a 30-second live AutoCAD capture (agent draws in an open DWG -> read-back -> independent review) as docs/assets/demo.gif, then uncomment the next line
<p align="center"><img src="docs/assets/demo.gif" alt="DraftSeal drawing and reviewing in live AutoCAD" width="880"></p>
-->

<p>
  <a href="docs/assets/learning-previews/learning-interior-bedroom.png"><img width="365" alt="CAD plan of a guest room and bathroom with openings and levels" src="docs/assets/learning-previews/learning-interior-bedroom.png"></a>
  <a href="docs/assets/learning-previews/learning-mechanical-shaft.png"><img width="365" alt="Keyed transmission shaft drawing with a section and tolerances" src="docs/assets/learning-previews/learning-mechanical-shaft.png"></a>
</p>

```sh
npx github:luomufanye-cloud/draftseal --target claude   # or --target codex
```

[Install and try it](#quick-start) · [Verification records](#verification-you-can-reproduce) · [Scope](#scope) · [Editable drawings](README.md#原创行业参考图展示6-张) · [QQ group **1106423166**](#community-and-feedback)

## Why DraftSeal

| What you care about | How DraftSeal handles it |
| --- | --- |
| **Many disciplines, drawn to their conventions** | Architecture, interiors, landscape, mechanical, and product design each have drawing-type profiles that check outlines, spacing, orientation, dimensions, and lineweights. Interiors can also drive plans, ceilings, elevations, sections, and casework from one project dataset ([drawing sets](references/shared-project-atlas.md)). [Discipline drafting and checks](references/professional-cad.md) |
| **Editable drawings straight from requirements** | Draw and edit inside the AutoCAD you have open: separate windows run in parallel and a wrong document token is rejected. Without AutoCAD, generate DXF offline. Reference images, scans, and PDFs can be redrawn faithfully. [Multi-window workflow](references/cad-task-coordination.md) |
| **Checked before it reaches you** | An independent reviewer reads only the original brief, source drawings, and output evidence. The review is bound to the final file's SHA-256, so any later edit needs a new review. [Delivery and independent review](references/customer-delivery.md) |
| **Revisions touch only what should change** | Targeted edits are checked in staging first. Entities outside the scope are compared against snapshots, and any unauthorized change blocks the write-back. |

## Scope

| Level | Typical task | Current status |
| :--- | :--- | :--- |
| L1 · Basic | A single plan or part drawn to explicit dimensions | 🟢 Recommended |
| L2 · Standard | Reference redraws, scoped component edits, casework multi-views | 🟢 Recommended |
| L3 · Combined | Shared multi-view drawing sets, linked plans/elevations/sections across rooms | 🟡 Conditional; run in stages |
| L4 · Complex | A full set of interdependent construction drawings | 🟠 Exploratory; no reliable delivery promised |
| L5 · Engineering design | Designing a scheme from scratch, structural calculation, full code compliance review | 🔴 Out of scope |

Levels describe task size, not a success-rate promise. The AI does not invent missing critical dimensions, and drawings used for construction or production must be reviewed by a qualified professional. See [capabilities.yaml](capabilities.yaml) for the verified level of each capability.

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
- **AutoCAD 2000 by default**: In-place `save` and explicit `cad_save_as` both write AutoCAD 2000 (AC1015), including drawings that were opened in a newer format; the saved header is read back and anything other than `AC1015` fails with `DWG_VERSION_READBACK_FAILED`. Offline DXF output keeps its existing version (R2013/R2018, required for true color and UTF-8 text), while `workbench_dwg_bridge` defaults to `r2000` for DWG.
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
