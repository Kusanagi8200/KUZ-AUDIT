import unittest

from preview_html import make_preview

HTML = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<title>Fixture</title><link rel="stylesheet" href="style.css"></head><body>
<form method="post"><input type="hidden" name="csrf" value="sensitive-fixture">
<input type="hidden" name="request_id" value="private-request"><input type="checkbox">
<button name="operation" value="CLONE">CLONE</button></form>
<a href="?action=report">TXT</a></body></html>"""


class PreviewTests(unittest.TestCase):
    def test_inert(self):
        result = make_preview(HTML, "body{color:white}")
        for forbidden in ("sensitive-fixture", "private-request", "<form", "<button", "<a ", "href=", "action=report"):
            self.assertNotIn(forbidden, result)
        self.assertIn("CLONE", result)
        self.assertIn("TXT", result)
        self.assertIn("<style>body{color:white}", result)

    def test_script_denied(self):
        with self.assertRaises(ValueError):
            make_preview(HTML.replace("</body>", "<script>alert(1)</script></body>"), "")

    def test_remote_stylesheet_denied(self):
        with self.assertRaises(ValueError):
            make_preview(HTML, "body{background:url(https://example.test/x)}")

    def test_changed_link_denied(self):
        with self.assertRaises(ValueError):
            make_preview(HTML.replace("style.css", "https://example.test/style.css"), "")

    def test_unbalanced_denied(self):
        with self.assertRaises(ValueError):
            make_preview(HTML.replace("</form>", ""), "")


if __name__ == "__main__":
    unittest.main()
