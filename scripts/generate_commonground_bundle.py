#!/usr/bin/env python3
"""Deterministically build the complete CommonGround Edge application bundle."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

ASSETS_RE = re.compile(r"(?m)^const ASSETS = (\{.*\});$")
ROUTES = {
    "/": ("apps/commonground/index.html", "text/html; charset=utf-8"),
    "/index.html": ("apps/commonground/index.html", "text/html; charset=utf-8"),
    "/app.js": ("apps/commonground/app.js", "text/javascript; charset=utf-8"),
    "/supabase-client.js": ("apps/commonground/supabase-client.js", "text/javascript; charset=utf-8"),
    "/commonground/knowledge-search.js": ("apps/commonground/knowledge-search.js", "text/javascript; charset=utf-8"),
    "/privacy-notice.html": ("apps/commonground/privacy-notice.html", "text/html; charset=utf-8"),
    "/commonground/supabase-client.js": ("apps/commonground/supabase-client.js", "text/javascript; charset=utf-8"),
    "/study-buddy/": ("apps/study-buddy/index.html", "text/html; charset=utf-8"),
    "/study-buddy/index.html": ("apps/study-buddy/index.html", "text/html; charset=utf-8"),
    "/study-buddy/app.js": ("apps/study-buddy/app.js", "text/javascript; charset=utf-8"),
    "/study-buddy/derivation.js": ("apps/study-buddy/derivation.js", "text/javascript; charset=utf-8"),
    "/study-buddy/session.js": ("apps/study-buddy/session.js", "text/javascript; charset=utf-8"),
    "/study-buddy/knowledge.js": ("apps/study-buddy/knowledge.js", "text/javascript; charset=utf-8"),
    "/study-buddy/solver.js": ("apps/study-buddy/solver.js", "text/javascript; charset=utf-8"),
    "/study-buddy/local-resume.js": ("apps/study-buddy/local-resume.js", "text/javascript; charset=utf-8"),
    "/study-buddy/development-pathways.js": ("apps/study-buddy/development-pathways.js", "text/javascript; charset=utf-8"),
    "/encyclopaedia/": ("apps/encyclopaedia/index.html", "text/html; charset=utf-8"),
    "/encyclopaedia/index.html": ("apps/encyclopaedia/index.html", "text/html; charset=utf-8"),
    "/encyclopaedia/app.js": ("apps/encyclopaedia/app.js", "text/javascript; charset=utf-8"),
    "/encyclopaedia/search-contract.js": ("apps/encyclopaedia/search-contract.js", "text/javascript; charset=utf-8"),
}

def render_bundle(index_source: str, root: Path) -> str:
    matches = list(ASSETS_RE.finditer(index_source))
    if len(matches) != 1:
        raise ValueError(f"expected exactly one ASSETS declaration, found {len(matches)}")
    assets = {}
    for route, (relative, content_type) in ROUTES.items():
        path = root / relative
        if not path.is_file():
            raise ValueError(f"required bundle source missing: {relative}")
        body = path.read_text(encoding="utf-8")
        if route == "/app.js":
            body = body.replace('from "./knowledge-search.js"', 'from "./commonground/knowledge-search.js"')
        assets[route] = {"body": body, "type": content_type}
    match = matches[0]
    replacement = "const ASSETS = " + json.dumps(assets, ensure_ascii=False, separators=(",", ":")) + ";"
    return index_source[:match.start()] + replacement + index_source[match.end():]

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when the committed bundle is stale")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    index_path = root / "supabase/functions/commonground-app/index.ts"
    original = index_path.read_text(encoding="utf-8")
    generated = render_bundle(original, root)
    if args.check:
        if generated != original:
            print("CommonGround Edge bundle is stale; run scripts/generate_commonground_bundle.py", file=sys.stderr)
            return 1
        print("Complete CommonGround Edge bundle matches all canonical application sources.")
        return 0
    if generated != original:
        index_path.write_text(generated, encoding="utf-8", newline="")
        print("Updated complete CommonGround Edge application bundle.")
    else:
        print("CommonGround Edge bundle is already current.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
