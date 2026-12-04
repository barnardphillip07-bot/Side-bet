"""Regression tests for deterministic, complete CommonGround Edge bundling."""
import importlib.util, json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/generate_commonground_bundle.py"
SPEC=importlib.util.spec_from_file_location("commonground_bundle",SCRIPT)
BUNDLE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(BUNDLE)

class CommonGroundBundleTests(unittest.TestCase):
    def test_complete_routes_are_built_from_canonical_sources(self):
        source=(ROOT/"supabase/functions/commonground-app/index.ts").read_text(encoding="utf-8")
        generated=BUNDLE.render_bundle(source,ROOT)
        assets=json.loads(BUNDLE.ASSETS_RE.search(generated).group(1))
        required={"/","/index.html","/app.js","/supabase-client.js","/commonground/knowledge-search.js","/study-buddy/","/study-buddy/index.html","/study-buddy/app.js","/study-buddy/derivation.js","/encyclopaedia/","/encyclopaedia/index.html","/encyclopaedia/app.js","/encyclopaedia/search-contract.js","/encyclopaedia/local-archive.html","/encyclopaedia/local-archive.js","/privacy-notice.html"}
        self.assertTrue(required.issubset(assets))
        self.assertEqual(assets["/"]["body"],(ROOT/"apps/commonground/index.html").read_text(encoding="utf-8"))
        self.assertIn("knowledge-search-form",assets["/"]["body"])
        self.assertIn("assurance-view",assets["/"]["body"])
        self.assertIn("derivation-check-button",assets["/study-buddy/"]["body"])
        self.assertIn("evaluateLinearDerivation",assets["/study-buddy/app.js"]["body"])
        self.assertIn("cg_encyclopaedia_search_snowflake",assets["/encyclopaedia/app.js"]["body"])
        self.assertIn("LOCAL ARCHIVE SNAPSHOT",assets["/encyclopaedia/local-archive.html"]["body"])
        self.assertIn("127.0.0.1:8765/encyclopaedia/local-archive.html",assets["/encyclopaedia/local-archive.html"]["body"])
        self.assertIn("local_read_server.py --archive",assets["/encyclopaedia/local-archive.html"]["body"])
        self.assertEqual(assets["/encyclopaedia/local-archive.js"]["body"],(ROOT/"apps/encyclopaedia/local-archive.js").read_text(encoding="utf-8"))

    def test_non_html_route_content_matches_source_byte_for_byte(self):
        source=(ROOT/"supabase/functions/commonground-app/index.ts").read_text(encoding="utf-8")
        assets=json.loads(BUNDLE.ASSETS_RE.search(BUNDLE.render_bundle(source,ROOT)).group(1))
        self.assertEqual(assets["/app.js"]["body"],(ROOT/"apps/commonground/app.js").read_text(encoding="utf-8").replace('from "./knowledge-search.js"', 'from "./commonground/knowledge-search.js"'))
        self.assertEqual(assets["/study-buddy/derivation.js"]["body"],(ROOT/"apps/study-buddy/derivation.js").read_text(encoding="utf-8"))

    def test_missing_source_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"required bundle source missing"):
            BUNDLE.render_bundle("const ASSETS = {};",ROOT/"missing")

if __name__=="__main__": unittest.main()
