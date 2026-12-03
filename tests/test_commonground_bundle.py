"""Regression tests for deterministic CommonGround Edge bundle generation."""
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
            "/app.js": {"body": "unchanged js", "type": "text/javascript; charset=utf-8"},
        }
        return "const ASSETS = " + json.dumps(assets, separators=(",", ":")) + ";\n"

    def test_both_html_routes_match_canonical_source(self):
        html = "<!doctype html>\n<nav>Study Buddy · Encyclopaedia</nav>\n"
        generated = BUNDLE.render_bundle(self.fixture(), html)
        assets = json.loads(generated.split("const ASSETS = ", 1)[1].split(";\n", 1)[0])
        self.assertEqual(assets["/"]["body"], html)
        self.assertEqual(assets["/index.html"]["body"], html)

    def test_non_html_assets_are_preserved(self):
        original = self.fixture()
        generated = BUNDLE.render_bundle(original, "<main>canonical</main>")
        before = json.loads(original.split("const ASSETS = ", 1)[1].split(";\n", 1)[0])
        after = json.loads(generated.split("const ASSETS = ", 1)[1].split(";\n", 1)[0])
        self.assertEqual(after["/app.js"], before["/app.js"])

    def test_generation_is_idempotent(self):
        generated = BUNDLE.render_bundle(self.fixture(), "<main>canonical</main>")
        self.assertEqual(BUNDLE.render_bundle(generated, "<main>canonical</main>"), generated)

    def test_missing_route_fails_closed(self):
        original = "const ASSETS = " + json.dumps({"/": {"body": "old", "type": "text/html; charset=utf-8"}}) + ";"
        with self.assertRaisesRegex(ValueError, "required HTML route missing"):
            BUNDLE.render_bundle(original, "<main/>")

if __name__ == "__main__":
    unittest.main()
