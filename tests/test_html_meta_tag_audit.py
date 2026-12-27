import unittest
from html_meta_tag_audit import audit

class MetaTests(unittest.TestCase):
    def test_complete_head(self):
        result = audit('<html><head><title>Example</title><meta name="description" content="D"><meta name="viewport" content="width=device-width"><link rel="canonical" href="https://example.test"></head></html>')
        self.assertEqual(result["title"], "Example")
        self.assertEqual(result["missingRecommended"], [])
    def test_duplicate_meta(self):
        result = audit('<head><meta name="description" content="a"><meta name="description" content="b"></head>')
        self.assertIn({"key": "description", "count": 2}, result["duplicates"])
    def test_missing_metadata(self):
        self.assertEqual(audit("<html><head></head></html>")["missingRecommended"], ["title", "meta:description", "meta:viewport", "link:canonical"])
    def test_ignores_body_metadata(self):
        result = audit('<body><meta name="description" content="x"><title>Body</title></body>')
        self.assertIsNone(result["title"])
        self.assertNotIn("description", [m["name"] for m in result["meta"]])

    def test_body_start_closes_unterminated_head(self):
        result = audit('<html><head><title>Head</title><body><meta name="description" content="body">')
        self.assertEqual(result["title"], "Head")
        self.assertEqual(result["meta"], [])
    def test_title_whitespace(self):
        self.assertEqual(audit("<head><title> A  B </title></head>")["title"], "A B")

if __name__ == "__main__": unittest.main()
