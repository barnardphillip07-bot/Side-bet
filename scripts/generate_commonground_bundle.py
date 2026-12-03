#!/usr/bin/env python3
"""Deterministically synchronise CommonGround HTML into its Edge Function bundle."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

ASSETS_RE = re.compile(r"(?m)^const ASSETS = (\{.*\});$")

def render_bundle(index_source: str, html_source: str) -> str:
    matches = list(ASSETS_RE.finditer(index_source))
    if len(matches) != 1:
        raise ValueError(f"expected exactly one ASSETS declaration, found {len(matches)}")
    match = matches[0]
    assets = json.loads(match.group(1))
    for route in ("/", "/index.html"):
        if route not in assets:
            raise ValueError(f"required HTML route missing from ASSETS: {route}")
        if assets[route].get("type") != "text/html; charset=utf-8":
            raise ValueError(f"unexpected content type for {route}")
        assets[route]["body"] = html_source
    replacement = "const ASSETS = " + json.dumps(assets, ensure_ascii=False, separators=(",", ":")) + ";"
    return index_source[:match.start()] + replacement + index_source[match.end():]

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when the committed bundle is stale")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    index_path = root / "supabase/functions/commonground-app/index.ts"
    html_path = root / "apps/commonground/index.html"
    original = index_path.read_text(encoding="utf-8")
    canonical_html = html_path.read_text(encoding="utf-8")
    generated = render_bundle(original, canonical_html)
    if args.check:
        if generated != original:
            print("CommonGround Edge bundle is stale; run scripts/generate_commonground_bundle.py", file=sys.stderr)
            return 1
        print("CommonGround Edge bundle matches canonical HTML.")
        return 0
    if generated != original:
        index_path.write_text(generated, encoding="utf-8", newline="")
        print("Updated embedded HTML routes from apps/commonground/index.html.")
    else:
        print("CommonGround Edge bundle already matches canonical HTML.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
