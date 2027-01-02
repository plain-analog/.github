#!/usr/bin/env python3
"""Auto-sync PlainAnalog organization profile/README.md from plain-analog/tools manifests.

Zero third-party dependencies (Python 3.9+ stdlib only). Reads public
`manifest.json` (plain-analog-tools/1) and `compatible.json`
(plain-analog-compatible/1) from `plain-analog/tools` (or local overrides for
testing) and updates the delimited auto-generated section in `profile/README.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_README = REPO_ROOT / "profile" / "README.md"
DEFAULT_TOOLS_REPO = "plain-analog/tools"
DEFAULT_TOOLS_REF = "main"
DEFAULT_PDKS_REPO = "plain-analog/pdks"

BEGIN_MARKER = "<!-- BEGIN AUTO-GENERATED: ECOSYSTEM -->"
END_MARKER = "<!-- END AUTO-GENERATED: ECOSYSTEM -->"

_RELEASE_TAG_RE = re.compile(r"/releases/download/([^/]+)/")


def _md_escape(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def _load_json_source(source: str) -> Dict[str, Any]:
    if source.startswith(("https://", "http://")):
        req = urllib.request.Request(
            source,
            headers={"User-Agent": "plain-analog-profile-sync/1"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            if getattr(resp, "status", 200) != 200:
                raise RuntimeError(f"HTTP {resp.status} fetching {source}")
            data = json.loads(resp.read().decode("utf-8"))
    else:
        data = json.loads(Path(source).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object from {source}")
    return data


def _extract_release_tag_from_url(url: Optional[str]) -> Optional[str]:
    if not isinstance(url, str) or not url:
        return None
    m = _RELEASE_TAG_RE.search(url)
    return m.group(1) if m else None


def _format_upstream_link(repo: Optional[str], homepage: Optional[str]) -> str:
    if isinstance(repo, str) and "/" in repo:
        return f"[`{_md_escape(repo)}`](https://github.com/{repo})"
    if isinstance(homepage, str) and homepage.startswith(("https://", "http://")):
        label = re.sub(r"^https?://", "", homepage).rstrip("/")
        return f"[{_md_escape(label)}]({homepage})"
    return "—"


def _format_tool_release(spec: Dict[str, Any]) -> str:
    parts: List[str] = []
    primary = spec.get("release_tag") or spec.get("version")
    if primary:
        parts.append(f"`{_md_escape(str(primary))}`")
    osdi_tag = _extract_release_tag_from_url(spec.get("osdi_checksums_url"))
    if osdi_tag:
        parts.append(f"`{_md_escape(osdi_tag)}`")
    eng_tag = _extract_release_tag_from_url(spec.get("engine_checksums_url"))
    if eng_tag and eng_tag != primary:
        parts.append(f"`{_md_escape(eng_tag)}`")
    return " + ".join(parts) if parts else "—"


def _format_tool_label(tid: str, spec: Dict[str, Any]) -> str:
    fmt = spec.get("format_version")
    if fmt:
        return f"**`{_md_escape(tid)}`** _(fmt {_md_escape(str(fmt))})_"
    return f"**`{_md_escape(tid)}`**"


def _format_toolbox_label(tb_id: str, tb_spec: Optional[Dict[str, Any]]) -> str:
    if not isinstance(tb_spec, dict):
        return f"`{_md_escape(tb_id)}`"
    if tb_spec.get("online_only"):
        return f"`{_md_escape(tb_id)}` _(online)_"
    if tb_spec.get("required"):
        return f"`{_md_escape(tb_id)}` _(core)_"
    return f"`{_md_escape(tb_id)}`"


def _ordered_tool_rows(manifest: Dict[str, Any]) -> List[Tuple[str, str, Optional[Dict[str, Any]], Dict[str, Any]]]:
    tools = manifest.get("tools") or {}
    toolboxes = manifest.get("toolboxes") or {}
    rows: List[Tuple[str, str, Optional[Dict[str, Any]], Dict[str, Any]]] = []
    seen = set()

    for tb_id, tb_spec in toolboxes.items():
        if not isinstance(tb_spec, dict):
            continue
        for tid in tb_spec.get("tools") or []:
            if tid in tools and tid not in seen:
                seen.add(tid)
                rows.append((tid, tb_id, tb_spec, tools[tid]))

    for tid, tspec in tools.items():
        if tid not in seen:
            rows.append((tid, "—", None, tspec))
    return rows


def _load_json_optional(source: str) -> Optional[Dict[str, Any]]:
    try:
        return _load_json_source(source)
    except (FileNotFoundError, urllib.error.HTTPError):
        return None


def _short_sha(value: Any) -> Optional[str]:
    if not isinstance(value, str):
        return None
    s = value.strip()
    if re.fullmatch(r"[0-9a-fA-F]{7,40}", s):
        return s[:7].lower()
    return None


def _format_pdk_upstream_pin(pid: str, data: Optional[Dict[str, Any]]) -> str:
    if not isinstance(data, dict):
        return "—"
    # Synthetic OpenPDK + OpenSTD lock (scripts/openpdk/upstream.json)
    openpdk_sha = _short_sha(data.get("openpdk"))
    openstd_sha = _short_sha(data.get("OpenSTD"))
    if openpdk_sha:
        parts = [f"`openpdk@{openpdk_sha}`"]
        if openstd_sha:
            parts.append(f"`OpenSTD@{openstd_sha}`")
        return " + ".join(parts)

    prov = data.get("provenance") if isinstance(data.get("provenance"), dict) else {}
    volare = data.get("volare") if isinstance(data.get("volare"), dict) else {}

    open_pdks_ver = prov.get("open_pdks_version")
    volare_sha = _short_sha(volare.get("commit"))
    if open_pdks_ver:
        ver_str = f"`open_pdks {_md_escape(str(open_pdks_ver))}`"
        if volare_sha:
            return f"{ver_str} (`volare@{volare_sha}`)"
        op_sha = _short_sha(prov.get("open_pdks_commit"))
        if op_sha:
            return f"{ver_str} (`@{op_sha}`)"
        return ver_str

    pdk_sha = _short_sha(prov.get("pdk_commit"))
    if pdk_sha:
        repo_url = str(prov.get("pdk_repo") or "").rstrip("/")
        repo_name = repo_url.rsplit("/", 1)[-1] if "/" in repo_url else pid
        return f"`{_md_escape(repo_name)}@{pdk_sha}`"

    return "—"


def resolve_pdk_upstream_pins(
    manifest: Dict[str, Any],
    pdks_dir: Optional[Path] = None,
) -> Dict[str, str]:
    pdks = manifest.get("pdks") or {}
    pins: Dict[str, str] = {}
    cache: Dict[str, Optional[Dict[str, Any]]] = {}

    def _fetch(repo: str, ref: str, rel_path: str) -> Optional[Dict[str, Any]]:
        if pdks_dir is not None:
            key = str(pdks_dir / rel_path)
        else:
            key = f"https://raw.githubusercontent.com/{repo}/{ref}/{rel_path}"
        if key not in cache:
            cache[key] = _load_json_optional(key)
        return cache[key]

    for pid, pspec in pdks.items():
        if not isinstance(pspec, dict):
            continue
        pdk_repo = str(pspec.get("upstream_repo") or DEFAULT_PDKS_REPO)
        ver = str(pspec.get("version") or "").strip()
        ref = f"v{ver}" if ver and not ver.startswith("v") else (ver or "main")
        # Try per-pack <pid>/upstream.json first; fall back to shared scripts/openpdk/upstream.json for mock*
        data = _fetch(pdk_repo, ref, f"{pid}/upstream.json")
        if data is None and pid.startswith("mock"):
            data = _fetch(pdk_repo, ref, "scripts/openpdk/upstream.json")
        pins[pid] = _format_pdk_upstream_pin(pid, data)
    return pins


def render_ecosystem_section(
    manifest: Dict[str, Any],
    compatible: Dict[str, Any],
    tools_repo: str = DEFAULT_TOOLS_REPO,
    pdk_upstream_pins: Optional[Dict[str, str]] = None,
) -> str:
    if manifest.get("schema") != "plain-analog-tools/1":
        raise ValueError(f"Unsupported manifest schema: {manifest.get('schema')!r}")
    if compatible.get("schema") != "plain-analog-compatible/1":
        raise ValueError(f"Unsupported compatible schema: {compatible.get('schema')!r}")

    dist = manifest.get("distribution") or {}
    release_tag = str(dist.get("release_tag") or dist.get("version") or "unknown")
    updated_at = str(dist.get("updated_at") or dist.get("build_date") or "")

    tool_rows = _ordered_tool_rows(manifest)
    toolboxes = manifest.get("toolboxes") or {}
    pdks = manifest.get("pdks") or {}
    profiles = manifest.get("profiles") or {}
    compat_tools = compatible.get("tools") or {}

    pdk_versions = sorted({str(p.get("version")) for p in pdks.values() if isinstance(p, dict) and p.get("version")})
    pdk_ver_label = f"`v{pdk_versions[0]}`" if len(pdk_versions) == 1 else ", ".join(f"`v{v}`" for v in pdk_versions)

    verified_compat_count = sum(
        1 for item in compat_tools.values() if isinstance(item, dict) and item.get("status") == "verified"
    )
    release_link = f"[`{_md_escape(release_tag)}`](https://github.com/{tools_repo}/releases/tag/{release_tag})"
    date_part = f" ({_md_escape(updated_at)})" if updated_at else ""

    lines: List[str] = [
        "## Ecosystem Snapshot (Auto-Synced)",
        "",
        (
            f"> Synced from [`{tools_repo}`](https://github.com/{tools_repo}) (`manifest.json` & `compatible.json`) — "
            f"Latest release {release_link}{date_part} · "
            f"**{len(tool_rows)}** Included tools across **{len(toolboxes)}** toolboxes · "
            f"**{len(pdks)}** Open PDKs ({pdk_ver_label}) · "
            f"**{verified_compat_count}** Verified Compatible external tool"
            + ("" if verified_compat_count == 1 else "s")
            + ". Full bilingual catalog at [`plain-analog.github.io/ecosystem.html`](https://plain-analog.github.io/ecosystem.html)."
        ),
        "",
        "### Included Tools & Toolboxes",
        "",
        "| Tool | Toolbox | Role | Release | License | Upstream |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for tid, tb_id, tb_spec, tspec in tool_rows:
        role = _md_escape(tspec.get("role") or tspec.get("name") or "")
        lic = f"`{_md_escape(tspec.get('license') or '—')}`"
        rel = _format_tool_release(tspec)
        upstream = _format_upstream_link(tspec.get("upstream_repo"), tspec.get("homepage"))
        lines.append(
            f"| {_format_tool_label(tid, tspec)} | {_format_toolbox_label(tb_id, tb_spec)} | {role} | {rel} | {lic} | {upstream} |"
        )

    # Concise profile & modular toolbox summary derived from manifest
    core_prof = profiles.get("core") or {}
    full_prof = profiles.get("full") or {}
    online_tbs = [tb_id for tb_id, tb in toolboxes.items() if isinstance(tb, dict) and tb.get("online_only")]
    core_tbs = ", ".join(f"`{t}`" for t in (core_prof.get("toolboxes") or []))
    full_extra_tbs = [t for t in (full_prof.get("toolboxes") or []) if t not in set(core_prof.get("toolboxes") or [])]
    full_extra_pdks = [p for p in (full_prof.get("pdks") or []) if p not in set(core_prof.get("pdks") or [])]

    profile_notes: List[str] = []
    if core_tbs:
        core_pdks = ", ".join(f"`{p}`" for p in (core_prof.get("pdks") or []))
        profile_notes.append(f"`--profile core` _(default; `minimal` alias)_: {core_tbs} + {core_pdks}")
    if full_extra_tbs or full_extra_pdks:
        adds = ", ".join([f"`{t}`" for t in full_extra_tbs] + [f"`{p}`" for p in full_extra_pdks])
        profile_notes.append(f"`--profile full`: adds {adds}")
    if online_tbs:
        otbs = ", ".join(f"`--toolbox {t}`" for t in online_tbs)
        profile_notes.append(f"Optional online-only Python venv toolboxes (never bundled in `-core`/`-full`): {otbs}")
    if profile_notes:
        lines.append("")
        lines.append("- " + "\n- ".join(profile_notes))

    # Open PDK Packs table
    core_pdk_set = set(core_prof.get("pdks") or [])
    full_pdk_set = set(full_prof.get("pdks") or [])
    pdk_heading_link = (
        f"[`plain-analog/pdks v{_md_escape(pdk_versions[0])}`](https://github.com/{DEFAULT_PDKS_REPO}/releases/tag/v{pdk_versions[0]})"
        if len(pdk_versions) == 1
        else f"[`plain-analog/pdks`](https://github.com/{DEFAULT_PDKS_REPO}) {pdk_ver_label}"
    )
    pins_map = pdk_upstream_pins or {}
    lines.extend([
        "",
        f"### Open PDK Packs ({pdk_heading_link})",
        "",
        "| PDK | Description | Upstream Pin | License | Profiles |",
        "| --- | --- | --- | --- | --- |",
    ])
    for pid, pspec in pdks.items():
        if not isinstance(pspec, dict):
            continue
        pdk_repo = str(pspec.get("upstream_repo") or DEFAULT_PDKS_REPO)
        pdk_link = f"[`{_md_escape(pid)}`](https://github.com/{pdk_repo}/tree/main/{pid})"
        desc = _md_escape(pspec.get("name") or pid)
        pin = pins_map.get(pid) or "—"
        lic = f"`{_md_escape(pspec.get('license') or '—')}`"
        in_profs: List[str] = []
        if pid in core_pdk_set:
            in_profs.append("`core`")
        if pid in full_pdk_set:
            in_profs.append("`full`")
        prof_str = ", ".join(in_profs) if in_profs else "`--pdk`"
        lines.append(f"| {pdk_link} | {desc} | {pin} | {lic} | {prof_str} |")

    lines.extend([
        "",
        f"- All **{len(pdks)}** packs ship in {pdk_heading_link} as self-contained `*-complete.tar.gz` archives with pre-bundled verified SPICE models, native TOA `lay` technology objects, 21 core `stdcells/` (plus 82 native BWP12T + Liberty on synthetic packs), and are pre-bundled in every `-core` and `-full` offline archive.",
    ])

    # Verified Compatible External Tools table
    lines.extend([
        "",
        "### Verified Compatible Ecosystem Tools",
        "",
    ])
    if compat_tools:
        lines.extend([
            "| Tool | Domain | Interop | Verified Ref | License | When to Use |",
            "| --- | --- | --- | --- | --- | --- |",
        ])
        for cid, cspec in compat_tools.items():
            if not isinstance(cspec, dict):
                continue
            cname = _md_escape(cspec.get("name") or cid)
            homepage = cspec.get("homepage") or (
                f"https://github.com/{cspec['upstream_repo']}" if cspec.get("upstream_repo") else None
            )
            tool_cell = f"[**{cname}**]({homepage})" if homepage else f"**{cname}**"
            domain = f"`{_md_escape(cspec.get('domain') or '—')}`"
            interop = _md_escape(cspec.get("interop_format") or "—")
            va = cspec.get("verified_against") or {}
            ref_parts: List[str] = []
            if va.get("upstream_ref"):
                ref_parts.append(f"`{_md_escape(str(va['upstream_ref']))}`")
            status = str(cspec.get("status") or "verified")
            if status != "verified":
                ref_parts.append(f"_({_md_escape(status)})_")
            ref_cell = " ".join(ref_parts) if ref_parts else "—"
            lic = f"`{_md_escape(cspec.get('license') or '—')}`"
            use_when = _md_escape(cspec.get("use_when") or "")
            lines.append(f"| {tool_cell} | {domain} | {interop} | {ref_cell} | {lic} | {use_when} |")
        lines.extend([
            "",
            "- External tools are verified asynchronously by [`compat-check.yml`](https://github.com/plain-analog/tools/actions/workflows/compat-check.yml) and are **never bundled** into `-core` or `-full` offline archives. Run `python3 bootstrap.py list-compatible` to inspect.",
        ])
    else:
        lines.append("_No verified compatible external tools registered yet._")

    return "\n".join(lines)


def splice_readme(existing_text: str, generated_block: str) -> str:
    start_idx = existing_text.find(BEGIN_MARKER)
    end_idx = existing_text.find(END_MARKER)
    if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
        raise ValueError(
            f"Target README must contain both {BEGIN_MARKER!r} and {END_MARKER!r} in order."
        )
    before = existing_text[: start_idx + len(BEGIN_MARKER)]
    after = existing_text[end_idx:]
    updated = f"{before}\n{generated_block}\n{after}"
    return updated.replace("\r\n", "\n").rstrip("\n") + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Sync plain-analog/.github/profile/README.md from plain-analog/tools.")
    ap.add_argument("--tools-repo", default=DEFAULT_TOOLS_REPO, help="GitHub owner/repo for tools manifests")
    ap.add_argument("--tools-ref", default=DEFAULT_TOOLS_REF, help="Git ref/tag in plain-analog/tools (default: main)")
    ap.add_argument("--manifest", help="Optional local path or URL to manifest.json")
    ap.add_argument("--compatible", help="Optional local path or URL to compatible.json")
    ap.add_argument("--pdks-dir", type=Path, help="Optional local plain-analog/pdks checkout for offline upstream pin lookup")
    ap.add_argument("--no-pdk-upstream", action="store_true", help="Skip fetching PDK upstream.json files")
    ap.add_argument("--readme", type=Path, default=DEFAULT_README, help="Path to profile/README.md")
    ap.add_argument("--write", action="store_true", help="Write updated README in place")
    ap.add_argument("--check", action="store_true", help="Exit 1 if README is out of date")
    ap.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON status summary")
    args = ap.parse_args(argv)

    manifest_src = (
        args.manifest
        or f"https://raw.githubusercontent.com/{args.tools_repo}/{args.tools_ref}/manifest.json"
    )
    compat_src = (
        args.compatible
        or f"https://raw.githubusercontent.com/{args.tools_repo}/{args.tools_ref}/compatible.json"
    )

    manifest = _load_json_source(manifest_src)
    compatible = _load_json_source(compat_src)
    pdk_pins = {} if args.no_pdk_upstream else resolve_pdk_upstream_pins(manifest, pdks_dir=args.pdks_dir)
    generated = render_ecosystem_section(
        manifest,
        compatible,
        tools_repo=args.tools_repo,
        pdk_upstream_pins=pdk_pins,
    )

    existing = args.readme.read_text(encoding="utf-8").replace("\r\n", "\n")
    updated = splice_readme(existing, generated)
    changed = updated != existing

    if args.write and changed:
        args.readme.write_text(updated, encoding="utf-8", newline="\n")

    dist = manifest.get("distribution") or {}
    payload = {
        "ok": (not changed) if args.check else True,
        "changed": changed,
        "written": bool(args.write and changed),
        "release_tag": dist.get("release_tag") or dist.get("version"),
        "included_tools": len(manifest.get("tools") or {}),
        "toolboxes": len(manifest.get("toolboxes") or {}),
        "pdks": len(manifest.get("pdks") or {}),
        "compatible_tools": len(compatible.get("tools") or {}),
        "readme": str(args.readme),
    }

    if args.as_json:
        print(json.dumps(payload, indent=2))
    else:
        state = "updated" if payload["written"] else ("out-of-date" if changed else "up-to-date")
        print(
            f"profile/README.md {state}: release={payload['release_tag']} "
            f"tools={payload['included_tools']} toolboxes={payload['toolboxes']} "
            f"pdks={payload['pdks']} compatible={payload['compatible_tools']}"
        )

    if args.check and changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
