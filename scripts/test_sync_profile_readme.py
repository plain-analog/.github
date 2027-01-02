"""Unit tests for scripts/sync_profile_readme.py (stdlib only)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import sync_profile_readme as spr

SAMPLE_MANIFEST = {
    "schema": "plain-analog-tools/1",
    "distribution": {
        "name": "plain-analog-tools",
        "version": "0.1.0",
        "release_tag": "v0.1.0-20270101.4",
        "updated_at": "2027-01-01",
    },
    "toolboxes": {
        "plain-core": {"required": True, "tools": ["toa"]},
        "open-sim": {"required": False, "tools": ["ngspice"]},
        "open-pv": {"required": False, "tools": ["pa-verify"]},
        "toolbox-adc": {"required": False, "online_only": True, "tools": ["adctoolbox"]},
        "open-em": {"required": False, "online_only": True, "tools": ["laylark-palace"]},
    },
    "profiles": {
        "core": {"toolboxes": ["plain-core", "open-sim", "open-pv"], "pdks": ["mock180"]},
        "full": {
            "toolboxes": ["plain-core", "open-sim", "open-pv"],
            "pdks": ["mock180", "ihp_sg13g2"],
        },
    },
    "tools": {
        "toa": {
            "name": "TOA",
            "role": "Plain-text circuit object model",
            "version": "0.3.4",
            "release_tag": "v0.3.4",
            "format_version": "0.3",
            "license": "MIT",
            "upstream_repo": "true-openaccess/toa",
        },
        "ngspice": {
            "name": "ngspice",
            "role": "Headless SPICE simulator",
            "version": "47",
            "release_tag": "ngspice-47",
            "license": "BSD-3-Clause",
            "upstream_repo": "ngspice/ngspice",
            "osdi_checksums_url": "https://github.com/plain-analog/tools/releases/download/ngspice-osdi-v0.4.0/SHA256SUMS",
        },
        "pa-verify": {
            "name": "pa-verify",
            "role": "Headless DRC/LVS/PEX CLI",
            "version": "0.30.14",
            "release_tag": "v0.30.14",
            "license": "GPL-3.0-or-later",
            "upstream_repo": "KLayout/klayout",
            "engine_checksums_url": "https://github.com/plain-analog/tools/releases/download/pv-engine-v0.30.14-r2/SHA256SUMS",
        },
        "adctoolbox": {
            "name": "ADCToolbox",
            "role": "ADC spectral metrics & calibration",
            "version": "0.9.4",
            "release_tag": "v0.9.4",
            "license": "MIT",
            "upstream_repo": "Arcadia-1/ADCToolbox",
            "online_only": True,
        },
        "laylark-palace": {
            "name": "laylark-palace",
            "role": "3D EM pipeline | Palace",
            "version": "0.1.0",
            "release_tag": "v0.1.0",
            "license": "MIT",
            "upstream_repo": "layout-lark/laylark-palace",
            "online_only": True,
        },
    },
    "pdks": {
        "mock180": {
            "name": "mock180 Synthetic Teaching CMOS",
            "version": "0.4.0",
            "license": "MIT",
            "upstream_repo": "plain-analog/pdks",
        },
        "mock130": {
            "name": "mock130 Synthetic Teaching CMOS",
            "version": "0.4.0",
            "license": "MIT",
            "upstream_repo": "plain-analog/pdks",
        },
        "ihp_sg13g2": {
            "name": "IHP SG13G2 Open PDK Complete Pack",
            "version": "0.4.0",
            "license": "Apache-2.0",
            "upstream_repo": "plain-analog/pdks",
        },
    },
}

SAMPLE_COMPATIBLE = {
    "schema": "plain-analog-compatible/1",
    "tools": {
        "analog-canvas": {
            "name": "Analog Canvas",
            "domain": "schematic",
            "upstream_repo": "cascode-ai/analog-canvas",
            "homepage": "https://github.com/cascode-ai/analog-canvas",
            "license": "AGPL-3.0-only",
            "interop_format": "RNL 0.4",
            "use_when": "Only when manual GUI schematic editing is explicitly requested.",
            "status": "verified",
            "verified_against": {
                "plain_analog_release": "v0.1.0-20270101.4",
                "upstream_ref": "mcp-v0.17.186",
            },
        }
    },
}


class SyncProfileReadmeTests(unittest.TestCase):
    def test_render_includes_all_tools_pdks_and_compatible(self) -> None:
        md = spr.render_ecosystem_section(SAMPLE_MANIFEST, SAMPLE_COMPATIBLE)
        self.assertIn("`v0.1.0-20270101.4`", md)
        self.assertIn("`ngspice-47` + `ngspice-osdi-v0.4.0`", md)
        self.assertIn("`v0.30.14` + `pv-engine-v0.30.14-r2`", md)
        self.assertIn("`toolbox-adc` _(online)_", md)
        self.assertIn("`open-em` _(online)_", md)
        self.assertIn("3D EM pipeline \\| Palace", md)
        self.assertIn("[`mock180`](https://github.com/plain-analog/pdks/tree/main/mock180)", md)
        self.assertIn("[`ihp_sg13g2`](https://github.com/plain-analog/pdks/tree/main/ihp_sg13g2)", md)
        self.assertIn("| [`mock130`](https://github.com/plain-analog/pdks/tree/main/mock130) | mock130 Synthetic Teaching CMOS | `v0.4.0` | `MIT` | `--pdk` |", md)
        self.assertIn("[**Analog Canvas**](https://github.com/cascode-ai/analog-canvas)", md)
        self.assertIn("`mcp-v0.17.186`", md)

    def test_cli_write_and_check_are_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mpath = root / "manifest.json"
            cpath = root / "compatible.json"
            rpath = root / "README.md"
            mpath.write_text(json.dumps(SAMPLE_MANIFEST), encoding="utf-8")
            cpath.write_text(json.dumps(SAMPLE_COMPATIBLE), encoding="utf-8")
            rpath.write_text(
                f"# Header\n\n{spr.BEGIN_MARKER}\nstale\n{spr.END_MARKER}\n\n## Footer\n",
                encoding="utf-8",
            )

            # Out of date -> --check returns 1
            rc_before = spr.main(["--manifest", str(mpath), "--compatible", str(cpath), "--readme", str(rpath), "--check"])
            self.assertEqual(rc_before, 1)

            # --write updates file with LF only
            rc_write = spr.main(["--manifest", str(mpath), "--compatible", str(cpath), "--readme", str(rpath), "--write"])
            self.assertEqual(rc_write, 0)
            raw = rpath.read_bytes()
            self.assertNotIn(b"\r\n", raw)
            txt = raw.decode("utf-8")
            self.assertTrue(txt.startswith("# Header\n"))
            self.assertTrue(txt.endswith("## Footer\n"))

            # Subsequent --check returns 0
            rc_after = spr.main(["--manifest", str(mpath), "--compatible", str(cpath), "--readme", str(rpath), "--check"])
            self.assertEqual(rc_after, 0)

    def test_missing_markers_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            spr.splice_readme("# No markers here\n", "content")


if __name__ == "__main__":
    unittest.main()
