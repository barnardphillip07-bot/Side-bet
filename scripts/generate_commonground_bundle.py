#!/usr/bin/env python3
"""Deterministically synchronise canonical CommonGround and Study Buddy assets into the Edge bundle."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

ASSETS_RE = re.compile(r"(?m)^const ASSETS = (\\{.*\\});$")
SOURCE_ROUTES = {
    "/": ("apps/commonground/index.html", "text/html; charset=utf-8"),
    "/index.html": ("apps/commonground/index.html", "text/html; charset=utf-8"),
    "/app.js": ("apps/commonground/app.js", "text/javascript; charset=utf-8"),
    "/knowledge-search.js": ("apps/commonground/knowledge-search.js", "text/javascript; charset=utf-8"),
    "/search-contract.js": ("apps/encyclopaedia/search-contract.js", "text/javascript; charset=utf-8"),
    "/study-buddy/": ("apps/study-buddy/index.html", "text/html; charset=utf-8"),
    "/study-buddy/app.js": ("apps/study-buddy/app.js", "text/javascript; charset=utf-8"),
}

def render_bundle(index_source: str, canonical_assets: dict[str, tuple[str, str]]) -> str:
    matches = list(ASSETS_RE.finditer(index_source))
    if len(matches) != 1:
        raise ValueError(f"expected exactly one ASSETS declaration, found {len(matches)}")
    match = matches[0]
    assets = json.loads(match.group(1))
    for route, (content_type, body) in canonical_assets.items():
        if not route.startswith("/") or not content_type or not isinstance(body, str):
            raise ValueError(f"invalid canonical asset declaration: {route}")
        existing = assets.get(route)
        if existing is not None and existing.get("type") != content_type:
            raise ValueError(f"unexpected content type for {route}")
        assets[route] = {"type": content_type, "body": body}
    for required in ("/", "/index.html", "/app.js", "/knowledge-search.js",
                     "/search-contract.js", "/study-buddy/", "/study-buddy/app.js"):
        if required not in assets:
            raise ValueError(f"required asset missing from bundle: {required}")
    replacement = "const ASSETS = " + json.dumps(
        assets, ensure_ascii=False, separators=(",", ":")
    ) + ";"
    return index_source[:match.start()] + replacement + index_source[match.end():]

def load_canonical_assets(root: Path) -> dict[str, tuple[str, str]]:
    return {
        route: (content_type, (root / relative_path).read_text(encoding="utf-8"))
        for route, (relative_path, content_type) in SOURCE_ROUTES.items()
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when the committed bundle is stale")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    index_path = root / "supabase/functions/commonground-app/index.ts"
    original = index_path.read_text(encoding="utf-8")
    generated = render_bundle(original, load_canonical_assets(root))
    if args.check:
        if generated != original:
            print("CommonGround Edge bundle is stale; run scripts/generate_commonground_bundle.py", file=sys.stderr)
            return 1
        print("CommonGround and Study Buddy Edge assets match canonical source.")
        return 0
    if generated != original:
        index_path.write_text(generated, encoding="utf-8", newline="")
        print("Updated embedded CommonGround, Encyclopaedia and Study Buddy assets.")
    else:
        print("Edge bundle already matches canonical source.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
