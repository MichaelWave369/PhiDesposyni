import copy
import unittest
from phidesposyni.witnesses import load_witnesses, validate_witnesses, summary

class WitnessTests(unittest.TestCase):
    def setUp(self):
        self.rows = load_witnesses()

    def test_seed(self):
        self.assertEqual(validate_witnesses(self.rows), [])
        self.assertEqual(len(self.rows), 9)

    def test_duplicate(self):
        self.rows.append(copy.deepcopy(self.rows[0]))
        self.assertTrue(validate_witnesses(self.rows))

    def test_reversed_range(self):
        self.rows[0]["composition_ce"] = [58, 48]
        self.assertTrue(validate_witnesses(self.rows))

    def test_boolean_date(self):
        self.rows[0]["composition_ce"] = [True, 58]
        self.assertTrue(validate_witnesses(self.rows))

    def test_carrier_precedes_composition(self):
        self.rows[8]["carrier"]["date_ce"] = [100, 150]
        self.assertTrue(validate_witnesses(self.rows))

    def test_unknown_track(self):
        self.rows[0]["track"] = "proven_appalachian_descent"
        self.assertTrue(validate_witnesses(self.rows))

    def test_missing_limitation(self):
        self.rows[0]["limitation"] = ""
        self.assertTrue(validate_witnesses(self.rows))

    def test_no_biological_upgrade(self):
        self.rows[8]["assessment"] = "proven_biological_edge"
        self.assertTrue(validate_witnesses(self.rows))

    def test_dependency_count(self):
        report = summary(self.rows)
        self.assertEqual(report["dependency_tags"]["paul"], 2)
        self.assertEqual(report["biological_edges_established"], 0)

    def test_invalid_rows(self):
        self.assertTrue(validate_witnesses([None]))
        self.assertTrue(validate_witnesses({}))

    def test_missing_dependency(self):
        self.rows[7]["dependency_group"] = ""
        self.assertTrue(validate_witnesses(self.rows))

    def test_unknown_carrier_date(self):
        self.rows[0]["carrier"]["date_ce"] = [48, 58]
        self.assertTrue(validate_witnesses(self.rows))
