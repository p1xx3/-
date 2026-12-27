"""Checks for the static landing page. Run with python -m unittest discover -s tests."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.anchors = []
        self.email_inputs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and attrs.get("href", "").startswith("#"):
            target = attrs["href"][1:]
            if target:
                self.anchors.append(target)
        if tag == "input" and attrs.get("type") == "email":
            self.email_inputs.append(attrs)


class LandingPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.page = Page()
        cls.page.feed(cls.html)

    def test_unique_ids(self):
        self.assertEqual([key for key, count in Counter(self.page.ids).items() if count > 1], [])

    def test_internal_links_have_targets(self):
        self.assertEqual(set(self.page.anchors) - set(self.page.ids), set())

    def test_contact_email_is_required_and_named(self):
        self.assertTrue(any(
            field.get("name") == "email" and "required" in field
            for field in self.page.email_inputs
        ))


if __name__ == "__main__":
    unittest.main()
