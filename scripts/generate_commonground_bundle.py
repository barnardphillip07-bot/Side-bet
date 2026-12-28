#!/usr/bin/env python3
"""Deterministically build the CommonGround and Study Buddy POC Edge bundles."""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

ASSETS_RE = re.compile(r"(?m)^const ASSETS = (\{.*\});$")
REQUIRED_EDGE_RUNTIME_MARKERS = (
    "const SECURITY_HEADERS = {",
    "Deno.serve((req: Request) => {",
    "const responseHeaders = new Headers({",
    'const responseBody = req.method === "HEAD"',
    "new Blob([body], { type: asset.type })",
    'response.headers.set("content-type", asset.type);',
)

def validate_edge_runtime(source: str) -> None:
    missing = [marker for marker in REQUIRED_EDGE_RUNTIME_MARKERS if marker not in source]
    if missing:
        raise ValueError("Edge runtime source is incomplete; missing: " + ", ".join(missing))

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
    validate_edge_runtime(index_source)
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

def render_study_buddy_bundle(common_bundle: str) -> str:
    """Preserve the Study Buddy-specific direct-string HTML response contract."""
    blob_response = """  const responseBody = req.method === "HEAD"
    ? null
    : new Blob([body], { type: asset.type });
  const response = new Response(responseBody, {
    status: 200,
    headers: responseHeaders,
  });
  response.headers.set("content-type", asset.type);
  return response;"""
    direct_response = """  // Return the source string directly. The Edge runtime previously exposed
  // bundled HTML as text/plain despite the Blob MIME type; set the response
  // Content-Type explicitly on the Response headers for browser rendering.
  const response = new Response(req.method === "HEAD" ? null : body, {
    status: 200,
    headers: responseHeaders,
  });
  // The Edge runtime may infer text/plain for string bodies; set the final
  // response header after construction so the browser receives the asset MIME.
  response.headers.set("content-type", asset.type);
  return response;"""
    if common_bundle.count(blob_response) != 1:
        raise ValueError("expected exactly one canonical Blob response block")
    return common_bundle.replace(blob_response, direct_response, 1)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail when either committed bundle is stale")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    common_path = root / "supabase/functions/commonground-app/index.ts"
    poc_path = root / "supabase/functions/study-buddy-poc/index.ts"
    common_resolver = root / "supabase/functions/commonground-app/route-resolver.js"
    poc_resolver = root / "supabase/functions/study-buddy-poc/route-resolver.js"
    original = common_path.read_text(encoding="utf-8")
    generated = render_bundle(original, root)
    poc_generated = render_study_buddy_bundle(generated)
    common_resolver_text = common_resolver.read_text(encoding="utf-8")
    poc_resolver_generated = common_resolver_text.replace(
        'const functionRoot = "/commonground-app";',
        'const functionRoot = "/study-buddy-poc";'
    )
    if poc_resolver_generated == common_resolver_text:
        raise ValueError("could not derive Study Buddy POC route resolver")
    checks = {
        "CommonGround Edge bundle": generated == original,
        "Study Buddy POC Edge bundle": poc_path.is_file() and poc_path.read_text(encoding="utf-8") == poc_generated,
        "Study Buddy POC route resolver": poc_resolver.is_file() and poc_resolver.read_text(encoding="utf-8") == poc_resolver_generated,
    }
    if args.check:
        failed = [name for name, ok in checks.items() if not ok]
        if failed:
            print("Stale generated artifacts: " + ", ".join(failed), file=sys.stderr)
            return 1
        print("CommonGround and Study Buddy POC Edge bundles match canonical application sources.")
        return 0
    if generated != original:
        common_path.write_text(generated, encoding="utf-8", newline="")
    if not poc_path.is_file() or poc_path.read_text(encoding="utf-8") != poc_generated:
        poc_path.write_text(poc_generated, encoding="utf-8", newline="")
    if not poc_resolver.is_file() or poc_resolver.read_text(encoding="utf-8") != poc_resolver_generated:
        poc_resolver.write_text(poc_resolver_generated, encoding="utf-8", newline="")
    print("Updated deterministic CommonGround and Study Buddy POC Edge bundles.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
