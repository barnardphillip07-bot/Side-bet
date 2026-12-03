"""Regression tests for deterministic CommonGround and Study Buddy Edge bundle generation."""
import importlib.util
import json
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/generate_commonground_bundle.py"
SPEC = importlib.util.spec_from_file_location("commonground_bundle", SCRIPT)
BUNDLE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUNDLE)

class CommonGroundBundleTests(unittest.TestCase):
    def fixture(self):
        assets = {
            "/": {"body": "old root", "type": "text/html; charset=utf-8"},
            "/index.html": {"body": "old index", "type": "text/html; charset=utf-8"},
            "/app.js": {"body": "old app", "type": "text/javascript; charset=utf-8"},
            "/supabase-client.js": {"body": "unchanged auth adapter", "type": "text/javascript; charset=utf-8"},
            "/privacy-notice.html": {"body": "unchanged notice", "type": "text/html; charset=utf-8"},
        }
        return "const ASSETS = " + json.dumps(assets, separators=(",", ":")) + ";\\n"

    def sources(self):
        return {
            "/": ("text/html; charset=utf-8", "<main>CommonGround</main>"),
            "/index.html": ("text/html; charset=utf-8", "<main>CommonGround</main>"),
            "/app.js": ("text/javascript; charset=utf-8", "import './knowledge-search.js';"),
            "/knowledge-search.js": ("text/javascript; charset=utf-8", "import '../encyclopaedia/search-contract.js';"),
            "/search-contract.js": ("text/javascript; charset=utf-8", "export const pageSize = 20;"),
            "/study-buddy/": ("text/html; charset=utf-8", "<main>Study Buddy</main>"),
            "/study-buddy/app.js": ("text/javascript; charset=utf-8", "export const lesson = true;"),
        }

    def test_all_canonical_assets_are_embedded_exactly(self):
        generated = BUNDLE.render_bundle(self.fixture(), self.sources())
        payload = generated.split("const ASSETS = ", 1)[1].split(";\\n", 1)[0]
        assets = json.loads(payload)
        for route, (content_type, body) in self.sources().items():
            self.assertEqual(assets[route]["type"], content_type)
            self.assertEqual(assets[route]["body"], body)

    def test_unrelated_existing_assets_are_preserved(self):
        original = self.fixture()
        generated = BUNDLE.render_bundle(original, self.sources())
        before = json.loads(original.split("const ASSETS = ", 1)[1].split(";\\n", 1)[0])
        after = json.loads(generated.split("const ASSETS = ", 1)[1].split(";\\n", 1)[0])
        self.assertEqual(after["/supabase-client.js"], before["/supabase-client.js"])
        self.assertEqual(after["/privacy-notice.html"], before["/privacy-notice.html"])

    def test_generation_is_idempotent(self):
        generated = BUNDLE.render_bundle(self.fixture(), self.sources())
        self.assertEqual(BUNDLE.render_bundle(generated, self.sources()), generated)

    def test_wrong_mime_type_fails_closed(self):
        bad = self.sources()
        bad["/app.js"] = ("text/html; charset=utf-8", "wrong")
        with self.assertRaisesRegex(ValueError, "unexpected content type"):
            BUNDLE.render_bundle(self.fixture(), bad)

    def test_required_routes_cannot_be_omitted(self):
        bad = self.sources()
        del bad["/study-buddy/app.js"]
        with self.assertRaisesRegex(ValueError, "required asset missing"):
            BUNDLE.render_bundle(self.fixture(), bad)

    def test_route_handler_has_nested_study_buddy_mapping_and_trailing_slash_redirect(self):
        edge = (Path(__file__).resolve().parents[1] / "supabase/functions/commonground-app/index.ts").read_text()
        self.assertIn('url.pathname.includes("/commonground-app/study-buddy/")', edge)
        self.assertIn('url.pathname.endsWith("/commonground-app/study-buddy")', edge)
        self.assertIn('url.pathname.slice(studyBuddyMarker + "/commonground-app".length)', edge)

if __name__ == "__main__":
    unittest.main()
