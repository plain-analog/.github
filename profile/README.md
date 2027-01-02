<p align="left">
  <a href="https://plain-analog.github.io/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://plain-analog.github.io/brand/plain-analog-wordmark-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset="https://plain-analog.github.io/brand/plain-analog-wordmark-light.svg">
      <img alt="PlainAnalog" src="https://plain-analog.github.io/brand/plain-analog-wordmark-dark.svg" height="44">
    </picture>
  </a>
</p>

**Loose, open, plain-text, AI-native analog & mixed-signal (AMS) IC design workflow.**

Website: [https://plain-analog.github.io/](https://plain-analog.github.io/) · Ecosystem Catalog: [`/ecosystem.html`](https://plain-analog.github.io/ecosystem.html) · Agent Index: [`/llms.txt`](https://plain-analog.github.io/llms.txt) · Master Skill: [`skills/plain-analog/SKILL.md`](https://github.com/plain-analog/tools/blob/main/skills/plain-analog/SKILL.md) · Brand & Badges: [`docs/brand-and-badges.md`](https://github.com/plain-analog/plain-analog.github.io/blob/main/docs/brand-and-badges.md)

---

## Positioning

PlainAnalog is a **loose, composable workflow proposal** built on independent plain-text open formats (`TOA 0.3`, `RNL 0.4`, `Laylark 0.2`, `Seancer`) and minimal native headless execution engines (`ngspice`, `pa-verify`) across Windows, macOS, and Linux (**zero Docker, zero WSL, zero Magic**).

### What PlainAnalog Is NOT

- **Not a monolithic Virtuoso GUI clone** trying to rebuild decades of interactive EDA suites in a browser.
- **Not a black-box "prompt-to-chip" wrapper** that bypasses SPICE physics, PVT corners, DRC, LVS, or parasitic extraction.
- **Not all-or-nothing lock-in** — adopt one format inside your existing SPICE/Virtuoso/Calibre flow, swap any simulator or verifier, or fork the full G0–G5 workflow.
- **Not a commercial/NDA PDK redistribution** — public repos carry only permissive synthetic teaching PDKs and open foundry PDKs.

---

## Repositories

| Repository | Role |
| --- | --- |
| [`plain-analog/tools`](https://github.com/plain-analog/tools) | Zero-binary turnkey installer (`install.sh` / `install.ps1` / stdlib `bootstrap.py`), modular `toolboxes`, `compatible.json`, `doctor --json`, version-locked agent skills, and signed `lite` / `-core` / `-full` multi-OS bundles |
| [`plain-analog/pdks`](https://github.com/plain-analog/pdks) | Normalized `plain-analog-pdk/1` open PDK packs with verified SPICE models, native TOA `lay` technology objects, 2.5D RC PEX stacks, 21 core `stdcells/`, and `pdk.py` tooling |
| [`plain-analog/project-template`](https://github.com/plain-analog/project-template) | Reference Git + TOA project layout (`AGENTS.md`, `STATE.yaml`, `project.yaml`, `scripts/run_flow.py`) and live-verified `mock180` 5T-OTA example (`examples/ota-5t-mock/`) |
| [`plain-analog/plain-analog.github.io`](https://github.com/plain-analog/plain-analog.github.io) | Quick-entry website & bilingual ecosystem catalog (`en` + `zh`), brand/badges, showcase renders, and `/llms.txt` agent portal |

---

<!-- BEGIN AUTO-GENERATED: ECOSYSTEM -->
## Ecosystem Snapshot (Auto-Synced)

> Synced from [`plain-analog/tools`](https://github.com/plain-analog/tools) (`manifest.json` & `compatible.json`) — Latest release [`v0.1.0-20270102.3`](https://github.com/plain-analog/tools/releases/tag/v0.1.0-20270102.3) (2027-01-02) · **10** Included tools across **6** toolboxes · **9** Open PDKs (`v0.6.1`) · **1** Verified Compatible external tool. Full bilingual catalog at [`plain-analog.github.io/ecosystem.html`](https://plain-analog.github.io/ecosystem.html).

### Included Tools & Toolboxes

| Tool | Toolbox | Role | Release | License | Upstream |
| --- | --- | --- | --- | --- | --- |
| **`toa`** _(fmt 0.3)_ | `plain-core` _(core)_ | Plain-text circuit object model, sealing, netlist assembly, and evidence ledger | `v0.3.4` | `MIT` | [`true-openaccess/toa`](https://github.com/true-openaccess/toa) |
| **`rnl`** _(fmt 0.4)_ | `plain-core` _(core)_ | Plain-text schematic annotations embedded inside SPICE/Spectre netlists | `core-v0.7.2` | `MIT` | [`rich-netlist/rnl`](https://github.com/rich-netlist/rnl) |
| **`laylark`** _(fmt 0.2)_ | `plain-core` _(core)_ | Plain-text procedural analog/mixed-signal layout language (.lyk), assertions, and GDSII generator | `core-v0.2.4` | `MIT` | [`layout-lark/laylark`](https://github.com/layout-lark/laylark) |
| **`ngspice`** | `open-sim` | Minimal headless SPICE circuit simulator with spinit, XSPICE code models, and OSDI compact models | `ngspice-47` + `ngspice-osdi-v0.4.0` | `BSD-3-Clause` | [`ngspice/ngspice`](https://github.com/ngspice/ngspice) |
| **`pa-verify`** | `open-pv` | Unified read-only headless DRC/LVS/2.5D-PEX CLI backed by pinned KLayout Python wheels and Qt-less pv-engine (strmrun + Ruby) | `v0.30.14` + `pv-engine-v0.30.14-r2` | `GPL-3.0-or-later` | [`KLayout/klayout`](https://github.com/KLayout/klayout) |
| **`seancer`** | `remote-eda` | Remote EDA job scheduler client for offloading simulation and physical verification runs (remote server use optional) | `client/v0.4.4` | `MIT` | [`many-question/seancer`](https://github.com/many-question/seancer) |
| **`toa-viewer`** | `viewers` | Optional interactive desktop browser for TOA libraries, interfaces, circuits, testbenches, layouts, and evidence records | `viewer-v0.1.4` | `MIT` | [`true-openaccess/toa`](https://github.com/true-openaccess/toa) |
| **`rnl-viewer`** | `viewers` | Optional interactive desktop viewer for RNL schematics and TOA libraries | `viewer-v0.7.3` | `MIT` | [`rich-netlist/rnl`](https://github.com/rich-netlist/rnl) |
| **`laylark-viewer`** | `viewers` | Optional interactive desktop viewer for Laylark (.lyk) layouts and GDSII inspection | `viewer-v0.2.4` | `MIT` | [`layout-lark/laylark`](https://github.com/layout-lark/laylark) |
| **`adctoolbox`** | `toolbox-adc` _(online)_ | Python toolkit for ADC spectral metrics (ENOB, SNDR, SFDR, THD), sine fitting, INL/DNL, and SAR/redundancy weight calibration | `v0.9.4` | `MIT` | [`Arcadia-1/ADCToolbox`](https://github.com/Arcadia-1/ADCToolbox) |

- `--profile core` _(default; `minimal` alias)_: `plain-core`, `open-sim`, `open-pv`, `remote-eda` + `mock180`
- `--profile full`: adds `viewers`, `sky130A`, `gf180mcuD`, `ihp_sg13g2`
- Optional online-only Python venv toolboxes (never bundled in `-core`/`-full`): `--toolbox toolbox-adc`

### Open PDK Packs ([`plain-analog/pdks v0.6.1`](https://github.com/plain-analog/pdks/releases/tag/v0.6.1))

| PDK | Description | Upstream Pin | License | Profiles |
| --- | --- | --- | --- | --- |
| [`mock180`](https://github.com/plain-analog/pdks/tree/main/mock180) | mock180 Synthetic Teaching CMOS (1P4M, 180 nm, 1.8 V) | `openpdk@e1d7db8` + `OpenSTD@8a67aa5` | `MIT` | `core`, `full` |
| [`mock130`](https://github.com/plain-analog/pdks/tree/main/mock130) | mock130 Synthetic Teaching CMOS (1P4M, 130 nm, 1.2 V) | `openpdk@e1d7db8` + `OpenSTD@8a67aa5` | `MIT` | `--pdk` |
| [`mock90`](https://github.com/plain-analog/pdks/tree/main/mock90) | mock90 Synthetic Teaching CMOS (1P4M, 90 nm, 1.2 V) | `openpdk@e1d7db8` + `OpenSTD@8a67aa5` | `MIT` | `--pdk` |
| [`mock65`](https://github.com/plain-analog/pdks/tree/main/mock65) | mock65 Synthetic Teaching CMOS (1P4M, 65 nm, 1.2 V) | `openpdk@e1d7db8` + `OpenSTD@8a67aa5` | `MIT` | `--pdk` |
| [`mock40`](https://github.com/plain-analog/pdks/tree/main/mock40) | mock40 Synthetic Teaching CMOS (1P4M, 40 nm, 1.1 V) | `openpdk@e1d7db8` + `OpenSTD@8a67aa5` | `MIT` | `--pdk` |
| [`mock28`](https://github.com/plain-analog/pdks/tree/main/mock28) | mock28 Synthetic Teaching CMOS (1P4M, 28 nm, 0.9 V) | `openpdk@e1d7db8` + `OpenSTD@8a67aa5` | `MIT` | `--pdk` |
| [`sky130A`](https://github.com/plain-analog/pdks/tree/main/sky130A) | SkyWater SKY130A Open PDK Complete Pack | `open_pdks 1.0.620` (`volare@c6d73a3`) | `Apache-2.0` | `full` |
| [`gf180mcuD`](https://github.com/plain-analog/pdks/tree/main/gf180mcuD) | GlobalFoundries GF180MCUD Open PDK Complete Pack | `open_pdks 1.0.620` (`volare@c6d73a3`) | `Apache-2.0` | `full` |
| [`ihp_sg13g2`](https://github.com/plain-analog/pdks/tree/main/ihp_sg13g2) | IHP SG13G2 Open PDK Complete Pack | `IHP-Open-PDK@8437402` | `Apache-2.0` | `full` |

- All **9** packs ship in [`plain-analog/pdks v0.6.1`](https://github.com/plain-analog/pdks/releases/tag/v0.6.1) as self-contained `*-complete.tar.gz` archives with pre-bundled verified SPICE models, native TOA `lay` technology objects, 21 core `stdcells/` (plus 82 native BWP12T + Liberty on synthetic packs), and are pre-bundled in every `-core` and `-full` offline archive.

### Verified Compatible Ecosystem Tools

| Tool | Domain | Interop | Verified Ref | License | When to Use |
| --- | --- | --- | --- | --- | --- |
| [**Analog Canvas**](https://github.com/cascode-ai/analog-canvas) | `schematic` | RNL 0.4 | `mcp-v0.17.186` | `AGPL-3.0-only` | Only when the user explicitly wants an interactive manual GUI schematic editor with RNL 0.4 import/export. |

- External tools are verified asynchronously by [`compat-check.yml`](https://github.com/plain-analog/tools/actions/workflows/compat-check.yml) and are **never bundled** into `-core` or `-full` offline archives. Run `python3 bootstrap.py list-compatible` to inspect.
<!-- END AUTO-GENERATED: ECOSYSTEM -->

---

## Quick Start

### One-Command Install (Modular Toolboxes · Auto-Detects `lite` / `-core` / `-full`)

```bash
# Linux / macOS (defaults to --profile core; --profile minimal kept as compatibility alias)
git clone https://github.com/plain-analog/tools.git
cd tools
./install.sh
. "$HOME/.plain-analog/env.sh"
python3 bootstrap.py doctor --json
```

```powershell
# Windows PowerShell 5.1+ (defaults to -Profile core)
git clone https://github.com/plain-analog/tools.git
Set-Location tools
.\install.ps1
. "$env:USERPROFILE\.plain-analog\env.ps1"
python bootstrap.py doctor --json
```

- **Inspect modular options**: `python3 bootstrap.py list-toolboxes` and `python3 bootstrap.py list-compatible`.
- **Customize what you pull**: `--toolbox plain-core,remote-eda --pdk none` for lightweight remote-cluster setups, `--profile full` for desktop viewers + open foundry PDKs, `--toolbox toolbox-adc` for optional online Python science toolboxes, or `bootstrap.py upgrade --toolbox viewers` to expand an existing prefix incrementally.
- **Release tiers**: Download `lite` (online bootstrapper), `-core` (headless air-gapped offline bundle), or `-full` (offline bundle with desktop viewers) from [`plain-analog/tools/releases`](https://github.com/plain-analog/tools/releases), all signed with Cosign & SLSA.

> Pass `--no-path` (`-NoPath`) to keep shell profiles untouched; cleanly revert anytime via `bootstrap.py env --remove` or `bootstrap.py uninstall`.

### Start with an AI Coding Agent

Point Codex, Claude Code, Antigravity, OpenCode, or another coding agent at:

- **Ecosystem index**: [`https://plain-analog.github.io/llms.txt`](https://plain-analog.github.io/llms.txt)
- **Installation playbook**: [`plain-analog/tools/INSTALL_FOR_AGENTS.md`](https://github.com/plain-analog/tools/blob/main/INSTALL_FOR_AGENTS.md)
- **Master workflow skill**: [`plain-analog/tools/skills/plain-analog/SKILL.md`](https://github.com/plain-analog/tools/blob/main/skills/plain-analog/SKILL.md)
- **Project contract**: [`plain-analog/project-template/AGENTS.md`](https://github.com/plain-analog/project-template/AGENTS.md)
- **Local PDK conversion SOP**: [`plain-analog/pdks/docs/CONVERT_PDK_FOR_AGENTS.md`](https://github.com/plain-analog/pdks/blob/main/docs/CONVERT_PDK_FOR_AGENTS.md)

### Bring Your Own Readonly PDK

Point `project.yaml` (`plain-analog-project/1`) at an external read-only directory outside Git — no proprietary models or foundry names ever enter version control.
