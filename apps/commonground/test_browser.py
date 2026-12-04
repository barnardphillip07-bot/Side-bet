"""Browser acceptance tests for the isolated synthetic CommonGround demonstration."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import unittest

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]


class CommonGroundDemoBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = partial(SimpleHTTPRequestHandler, directory=str(REPO_ROOT))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True, args=["--no-sandbox"])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 900})
        self.page = self.context.new_page()
        self.errors = []
        self.requests = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("request", lambda request: self.requests.append(request.url))
        self.page.goto(self.base_url + "/apps/commonground/?demo=1", wait_until="networkidle")

    def tearDown(self):
        self.assertEqual(self.errors, [], "Uncaught browser errors: " + str(self.errors))
        self.assertFalse(any("supabase.co" in url for url in self.requests),
                         "Synthetic demo must not call the live Supabase project.")
        self.context.close()

    def tab(self, name):
        self.page.locator('[data-tab="' + name + '"]').click()

    def test_local_board_exchange_note_emergent_assurance_and_search_boundary(self):
        self.assertTrue(self.page.locator("#workspace").is_visible())
        self.assertFalse(self.page.locator("#invite-panel").is_visible())
        self.assertIn("No Supabase reads or writes occur",
                      self.page.locator("#workspace-feedback").inner_text())

        self.page.locator("#alias").fill("Demo learner")
        self.page.locator("#kind").select_option("request")
        self.page.locator("#topic").fill("astronomy")
        self.page.locator("#detail").fill("Looking for an introduction to orbital motion.")
        self.page.locator("#publish-button").click()
        self.assertIn("synthetic demo memory only", self.page.locator("#publish-feedback").inner_text())

        self.tab("matches")
        self.page.get_by_role("button", name="Propose local demo exchange").click()
        self.page.get_by_role("button", name="Simulate second participant agreement").click()
        self.assertIn("accepted", self.page.locator("#exchanges-list").inner_text())

        self.tab("library")
        options = self.page.locator("#note-exchange option")
        self.assertGreaterEqual(options.count(), 2)
        self.page.locator("#note-exchange").select_option(options.nth(1).get_attribute("value"))
        self.page.locator("#note-topic").fill("Newton's second law")
        self.page.locator("#knowledge-note").fill("Net force divided by mass gives acceleration.")
        self.page.locator("#save-note-button").click()
        self.assertIn("saved locally", self.page.locator("#note-feedback").inner_text())
        self.assertIn("Newton's second law", self.page.locator("#library-list").inner_text())

        self.tab("emergent")
        self.page.locator("#emergent-title").fill("Orbital motion question")
        self.page.locator("#emergent-content").fill("Explore how gravity and tangential velocity shape an orbit.")
        self.page.locator("#emergent-create-button").click()
        self.assertIn("Orbital motion question", self.page.locator("#emergent-list").inner_text())

        self.tab("assurance")
        self.assertIn("12 criteria remain BLOCKED", self.page.locator("#assurance-summary").inner_text())

        self.page.locator("#knowledge-search-query").fill("Newton")
        self.page.locator("#knowledge-search-button").click()
        self.assertIn("live Encyclopaedia search is disabled",
                      self.page.locator("#knowledge-search-status").inner_text())

    def test_study_buddy_navigation_stays_within_local_preview(self):
        link = self.page.locator("#study-buddy-link")
        self.assertTrue(link.is_visible())
        self.assertTrue(link.get_attribute("href").endswith("../study-buddy/"))
        link.click()
        self.assertIn("Study Buddy", self.page.title())
        self.assertTrue(self.page.get_by_role("button", name="Check my derivation").is_visible())


if __name__ == "__main__":
    unittest.main()
