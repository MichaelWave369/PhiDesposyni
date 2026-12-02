import unittest
from phidesposyni.appalachia import load, validate, report, select

class AppalachiaTests(unittest.TestCase):
    def setUp(self):
        self.rows = load()

    def test_seed(self):
        self.assertEqual(validate(self.rows), [])
        self.assertEqual(len(self.rows), 14)

    def test_region(self):
        selected = select(self.rows, region="kentucky")
        self.assertTrue(selected)
        self.assertTrue(all("Kentucky" in row["regions"] for row in selected))

    def test_kind(self):
        self.assertEqual([r["id"] for r in select(self.rows, kind="record_gap")], ["A007"])

    def test_combined_filter(self):
        self.assertEqual(len(select(self.rows, "Virginia", "record_gap")), 1)

    def test_no_match(self):
        self.assertEqual(report(self.rows, "Mars")["lead_count"], 0)

    def test_duplicate_id(self):
        self.rows.append(self.rows[0].copy())
        self.assertTrue(validate(self.rows))

    def test_missing_locator(self):
        self.rows[0]["locator"] = ""
        self.assertTrue(validate(self.rows))

    def test_bad_url(self):
        self.rows[0]["url"] = "https://["
        self.assertTrue(validate(self.rows))

    def test_bad_range(self):
        self.rows[0]["event_ce"] = [1700, 1600]
        self.assertTrue(validate(self.rows))

    def test_boolean_date(self):
        self.rows[0]["event_ce"] = [True, 1700]
        self.assertTrue(validate(self.rows))

    def test_missing_date(self):
        del self.rows[0]["event_ce"]
        self.assertTrue(validate(self.rows))

    def test_unknown_date(self):
        self.rows[0]["event_ce"] = None
        self.assertEqual(validate(self.rows), [])

    def test_no_parentage_upgrade(self):
        self.rows[0]["individual_parentage_established"] = True
        self.assertTrue(validate(self.rows))

    def test_no_acquisition_upgrade(self):
        self.rows[1]["acquisition"] = "acquired"
        self.assertTrue(validate(self.rows))

    def test_abstract_not_full_review(self):
        self.rows[-1]["review"] = "public_summary"
        self.assertTrue(validate(self.rows))

    def test_report_no_proof(self):
        result = report(self.rows)
        self.assertEqual(result["primary_records_acquired"], 0)
        self.assertFalse(result["individual_parentage_established"])

    def test_malformed(self):
        self.assertTrue(validate([None]))
        self.assertTrue(validate({}))
        self.rows[0]["regions"] = [None]
        self.assertTrue(validate(self.rows))

    def test_missing_next_action(self):
        self.rows[0]["next_action"] = ""
        self.assertTrue(validate(self.rows))
