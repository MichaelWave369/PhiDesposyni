import copy
import unittest
from phidesposyni.genealogy import load, validate, assess, audit_chain

def fixture():
    people = [{"id":f"P00{i}", "label":label, "birth_ce":[year,year],
               "classification":"synthetic", "identity_note":"Fictional test entity"}
              for i,label,year in [(1,"Example A",1700),(2,"Example B",1730),(3,"Example C",1760)]]
    records = []
    for i, parent, child, year in [(1,"P001","P002",1730),(2,"P001","P002",1750),(3,"P002","P003",1760),(4,"P002","P003",1780)]:
        records.append({"id":f"D00{i}", "parent":parent,"child":child,
                        "repository":"Synthetic repository","collection":"Synthetic collection",
                        "locator":f"page {i}","origin_group":f"origin{i}","observation":"Synthetic direct assertion",
                        "limitation":"Fictional, not historical","url":"https://example.invalid/test",
                        "record_ce":[year,year],"sha256":str(i)*64,"assertion":"supports_biological_parent",
                        "review":"reviewed_original","review_note":"Synthetic review"})
    candidates = [{"id":f"K00{i}","parent":p,"child":c,"identity_review":"reviewed",
                   "identity_rationale":"Synthetic identity review","limitation":"Fictional"}
                  for i,p,c in [(1,"P001","P002"),(2,"P002","P003")]]
    return {"mode":"synthetic","people":people,"records":records,"candidates":candidates}

class GenealogyTests(unittest.TestCase):
    def setUp(self):
        self.d = fixture()

    def check(self):
        return validate(self.d, allow_synthetic=True)

    def report(self):
        return assess(self.d,"K001",allow_synthetic=True)

    def test_empty_historical_registry(self):
        data = load()
        self.assertEqual(validate(data), [])
        self.assertEqual(data["records"], [])

    def test_synthetic_default_denied(self):
        self.assertTrue(validate(self.d))
        with self.assertRaises(ValueError): assess(self.d,"K001")

    def test_positive_gate_not_certification(self):
        self.assertEqual(self.check(), [])
        report = self.report()
        self.assertEqual(report["review_gate"], "eligible_for_human_review")
        self.assertFalse(report["biological_parentage_certified"])

    def test_duplicate_origin(self):
        self.d["records"][1]["origin_group"] = " ORIGIN1 "
        self.assertIn("insufficient_independent_originals", self.report()["blockers"])

    def test_duplicate_digest(self):
        self.d["records"][1]["sha256"] = self.d["records"][0]["sha256"]
        self.assertIn("insufficient_independent_originals", self.report()["blockers"])

    def test_derivative_not_original(self):
        self.d["records"][1]["review"] = "reviewed_derivative"
        self.assertEqual(self.report()["review_gate"], "blocked")

    def test_context_not_parentage(self):
        self.d["records"][1]["assertion"] = "context_only"
        self.assertEqual(self.report()["review_gate"], "blocked")

    def test_unreviewed_record(self):
        self.d["records"][1]["review"] = "unreviewed"
        self.assertEqual(self.report()["review_gate"], "blocked")

    def test_unresolved_identity(self):
        self.d["candidates"][0]["identity_review"] = "unresolved"
        self.assertIn("identity_unresolved", self.report()["blockers"])

    def test_conflict_cannot_be_omitted(self):
        record = copy.deepcopy(self.d["records"][0])
        record.update(id="D005", assertion="contradicts_biological_parent", review="unreviewed")
        self.d["records"].append(record)
        self.assertEqual(self.report()["conflict_records"], ["D005"])
        self.assertEqual(self.report()["review_gate"], "blocked")

    def test_reverse_conflict(self):
        record = copy.deepcopy(self.d["records"][0])
        record.update(id="D005", parent="P002", child="P001")
        self.d["records"].append(record)
        self.assertIn("contradictory_evidence", self.report()["blockers"])

    def test_chronology(self):
        self.d["people"][0]["birth_ce"] = [1725,1728]
        self.assertIn("chronology_unresolved", self.report()["blockers"])

    def test_record_precedes_child(self):
        self.d["records"][0]["record_ce"] = [1710,1710]
        self.assertEqual(self.report()["review_gate"], "blocked")

    def test_digest_required(self):
        self.d["records"][0]["sha256"] = "invalid"
        self.assertTrue(self.check())

    def test_missing_locator(self):
        self.d["records"][0]["locator"] = ""
        self.assertTrue(self.check())

    def test_bad_url(self):
        self.d["records"][0]["url"] = "https://["
        self.assertTrue(self.check())

    def test_missing_review_note(self):
        self.d["records"][0]["review_note"] = ""
        self.assertTrue(self.check())

    def test_unknown_person(self):
        self.d["records"][0]["child"] = "P999"
        self.assertTrue(self.check())

    def test_duplicate_candidate(self):
        c = copy.deepcopy(self.d["candidates"][0])
        c["id"] = "K003"
        self.d["candidates"].append(c)
        self.assertTrue(self.check())

    def test_connected_chain_not_certified(self):
        report = audit_chain(self.d,["K001","K002"],allow_synthetic=True)
        self.assertTrue(report["all_steps_eligible_for_human_review"])
        self.assertFalse(report["biological_descent_established"])

    def test_chain_rejects_gaps(self):
        with self.assertRaises(ValueError):
            audit_chain(self.d,["K002","K001"],allow_synthetic=True)

    def test_chain_blocked_by_one_step(self):
        self.d["records"][3]["review"] = "unreviewed"
        report = audit_chain(self.d,["K001","K002"],allow_synthetic=True)
        self.assertFalse(report["all_steps_eligible_for_human_review"])

    def test_malformed(self):
        self.assertTrue(validate(None))
        self.d["records"][0]["child"] = []
        self.assertTrue(self.check())

    def test_no_living_person(self):
        self.d["mode"] = "historical"
        self.d["people"][0]["classification"] = "living"
        self.assertTrue(validate(self.d))
