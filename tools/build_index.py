#!/usr/bin/env python3
"""Check every simulators/*.toml entry and write INDEX.md from them.

    python3 tools/build_index.py          # write INDEX.md
    python3 tools/build_index.py --check  # fail if an entry is invalid or INDEX.md is stale

Standard library only (Python 3.11+).
"""

from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ("experimental", "tested", "validated")
PROVIDERS = ("upstream", "index")
ACCESS = ("public", "private")
REQUIRED = {
    "": ("name", "title", "summary", "use_for", "not_for", "source", "access", "license"),
    "adapter": (
        "package", "provided_by", "runops", "executable", "ships_executable", "continue", "checks_inputs",
    ),
    "verification": ("level", "tested_versions", "evidence"),
}


def load(path: Path) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def problems(path: Path, entry: dict) -> list[str]:
    out = []
    for table, keys in REQUIRED.items():
        section = entry.get(table, {}) if table else entry
        if table and not isinstance(section, dict):
            out.append(f"[{table}] is missing")
            continue
        out += [f"{table + '.' if table else ''}{k} is missing" for k in keys if k not in section]
    if entry.get("name") != path.stem:
        out.append(f"name must equal the file name ({path.stem!r})")
    if entry.get("access") not in ACCESS:
        out.append(f"access must be one of {ACCESS}")
    adapter, check = entry.get("adapter", {}), entry.get("verification", {})
    for key in ("ships_executable", "continue", "checks_inputs"):
        if key in adapter and not isinstance(adapter[key], bool):
            out.append(f"adapter.{key} must be true or false")
    if adapter.get("provided_by") not in PROVIDERS:
        out.append(f"adapter.provided_by must be one of {PROVIDERS}")
    if adapter.get("provided_by") == "index" and not (ROOT / "adapters" / path.stem).is_dir():
        out.append(f"adapter.provided_by = 'index' needs adapters/{path.stem}/")
    if check.get("level") not in LEVELS:
        out.append(f"verification.level must be one of {LEVELS}")
    if check.get("level") in ("tested", "validated") and not check.get("evidence"):
        out.append("a tested or validated entry needs evidence")
    for key in ("use_for", "not_for"):
        if not isinstance(entry.get(key, []), list) or not entry.get(key):
            out.append(f"{key} must be a non-empty list")
    return [f"{path.relative_to(ROOT)}: {p}" for p in out]


def render(entries: list[dict]) -> str:
    lines = [
        "# Index",
        "",
        "`tools/build_index.py` が `simulators/*.toml` から生成します。手で編集しないでください。",
        "",
        "| simulator | 何をするか | 検証 | adapter | 入手 |",
        "|---|---|---|---|---|",
    ]
    for e in entries:
        a, v = e["adapter"], e["verification"]
        lines.append(
            f"| [{e['title']}](#{e['name']}) (`{e['name']}`) | {e['summary']} | {v['level']} | "
            f"{a['provided_by']} | {e['access']} |"
        )
    for e in entries:
        a, v = e["adapter"], e["verification"]
        lines += [
            "",
            f"## {e['name']}",
            "",
            f"**{e['title']}** — {e['summary']}",
            "",
            f"- source: {e['source']}（{e['access']}、license: {e['license']}）",
            f"- package: `{a['package']}`（adapter: {a['provided_by']}、runops {a['runops']}、"
            f"実行ファイル `{a['executable']}`"
            + ("" if a["ships_executable"] else "。package では入らず、build して path を指定する")
            + "）",
            f"- `runo new --continue`: {'対応' if a['continue'] else '非対応'}"
            f"、入力検査（`check_inputs`）: {'あり' if a['checks_inputs'] else 'なし'}",
            f"- 検証: **{v['level']}**（確認した版 {v['tested_versions']}）",
            "",
            "使える問い:",
            "",
            *[f"- {x}" for x in e["use_for"]],
            "",
            "向かない用途・制約:",
            "",
            *[f"- {x}" for x in e["not_for"]],
        ]
        if v.get("evidence"):
            lines += ["", "根拠:", "", *[f"- {x}" for x in v["evidence"]]]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="do not write; fail if INDEX.md is stale")
    args = parser.parse_args()
    paths = sorted((ROOT / "simulators").glob("*.toml"))
    entries, errors = [], []
    for path in paths:
        try:
            entry = load(path)
        except tomllib.TOMLDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
            continue
        errors += problems(path, entry)
        entries.append(entry)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    text = render(entries)
    target = ROOT / "INDEX.md"
    if args.check:
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            print("INDEX.md is stale: run python3 tools/build_index.py", file=sys.stderr)
            return 1
        print(f"{len(entries)} entries ok")
        return 0
    target.write_text(text, encoding="utf-8")
    print(f"wrote INDEX.md ({len(entries)} entries)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
