import tempfile
import unittest
from pathlib import Path
from html.parser import HTMLParser
from phidesposyni.atlas import build, render, read, founder_errors, link

class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.anchors = [], []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs: self.ids.append(attrs["id"])
        if tag == "a" and attrs.get("href", "").startswith("#"): self.anchors.append(attrs["href"][1:])

class AtlasTests(unittest.TestCase):
    def setUp(self):
        self.founder = read("founder")
        self.migrations = read("migrations")
        self.args = [read(n) for n in ("sources","claims","ancient_witnesses","relationship_graph","appalachia")] + [self.founder, read("cymru")]
    def test_build(self):
        with tempfile.TemporaryDirectory() as d:
            build(d)
            self.assertEqual({p.name for p in Path(d).iterdir()}, {"index.html","atlas.css","atlas.js",".nojekyll"})
    def test_deterministic(self):
        self.assertEqual(render(*self.args, migrations=self.migrations), render(*self.args, migrations=self.migrations))
    def test_anchors(self):
        p = Inspector()
        p.feed(render(*self.args, migrations=self.migrations))
        self.assertEqual(len(p.ids), len(set(p.ids)))
        self.assertFalse(set(p.anchors) - set(p.ids))
    def test_founder(self):
        page = render(*self.args, migrations=self.migrations)
        for surname in ("Hughes","Rowe","Meek","Pack"): self.assertIn(surname, page)
        self.assertIn("not verified pedigrees", page)
        self.assertNotIn("N011", page)
    def test_privacy_field_rejected(self):
        self.founder["address"] = "synthetic"
        self.assertTrue(founder_errors(self.founder))
        with self.assertRaisesRegex(ValueError, "unexpected founder fields"):
            render(*self.args, migrations=self.migrations)
    def test_no_descent_claim(self):
        page = render(*self.args, migrations=self.migrations)
        self.assertEqual(page.count("Biological descent not established"), 4)
    def test_escape(self):
        self.args[0][0]["title"] = "<script>alert(1)</script>"
        page = render(*self.args, migrations=self.migrations)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)
    def test_bad_link(self):
        with self.assertRaises(ValueError): link("javascript:alert(1)", "bad")
    def test_invalid_graph(self):
        self.args[3]["routes"][0]["edges"] = ["E999"]
        with self.assertRaises(ValueError): render(*self.args, migrations=self.migrations)
    def test_no_js_required(self):
        page = render(*self.args, migrations=self.migrations)
        self.assertIn('id="A014"', page)
        self.assertIn('id="W009"', page)
        self.assertIn('id="R003"', page)
