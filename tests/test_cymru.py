import unittest
from phidesposyni.cymru import load, validate, plan, BRANCHES
from phidesposyni.atlas import render, read

class CymruTests(unittest.TestCase):
    def setUp(self):
        self.rows = load()

    def test_seed(self):
        self.assertEqual(validate(self.rows), [])
        self.assertEqual(len(self.rows), 13)

    def test_all_branches_same_leads(self):
        for branch in BRANCHES:
            result = plan(self.rows, branch)
            self.assertEqual(result["leads"], self.rows)
            self.assertFalse(result["founder_link_established"])

    def test_colonial_dependencies(self):
        result = plan(self.rows, "Rowe", "colonial")
        self.assertEqual(result["lead_count"], 2)
        self.assertEqual(result["dependency_groups"], ["welsh_tract"])

    def test_unknown_branch(self):
        with self.assertRaises(ValueError): plan(self.rows, "Unknown")

    def test_unknown_track(self):
        with self.assertRaises(ValueError): plan(self.rows, track="royal")

    def test_no_link_upgrade(self):
        self.rows[0]["founder_link_established"] = True
        self.assertTrue(validate(self.rows))

    def test_no_acquisition_upgrade(self):
        self.rows[0]["primary_record_acquired"] = True
        self.assertTrue(validate(self.rows))

    def test_bad_url(self):
        self.rows[0]["url"] = "javascript:alert(1)"
        self.assertTrue(validate(self.rows))

    def test_duplicate(self):
        self.rows.append(self.rows[0].copy())
        self.assertTrue(validate(self.rows))

    def test_missing_limitation(self):
        self.rows[0]["limitation"] = ""
        self.assertTrue(validate(self.rows))

    def test_malformed(self):
        self.assertTrue(validate([None]))
        self.rows[0]["track"] = []
        self.assertTrue(validate(self.rows))

    def test_atlas(self):
        page = render(*(read(n) for n in ("sources","claims","ancient_witnesses","relationship_graph","appalachia","founder")), self.rows, migrations=read("migrations"))
        self.assertIn('id="Y013"', page)
        self.assertIn('id="cymru"', page)
        self.assertIn("No founder-family connection established", page)

    def test_atlas_rejects_invalid_leads(self):
        self.rows[0]["founder_link_established"] = True
        with self.assertRaises(ValueError):
            render(*(read(n) for n in ("sources","claims","ancient_witnesses","relationship_graph","appalachia","founder")), self.rows)
