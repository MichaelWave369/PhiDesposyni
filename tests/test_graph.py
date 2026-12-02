import unittest
from phidesposyni.graph import load, validate, audit

class GraphTests(unittest.TestCase):
    def setUp(self):
        self.g, self.c, self.w = load()

    def errors(self):
        return validate(self.g, self.c, self.w)

    def test_seed(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(len(self.g["nodes"]), 10)
        self.assertEqual(len(self.g["edges"]), 11)

    def test_all_routes_blocked(self):
        for route in self.g["routes"]:
            report = audit(self.g, self.c, self.w, route["id"])
            self.assertTrue(report["connected_research_route"])
            self.assertFalse(report["biological_descent_established"])
            self.assertTrue(report["blockers"])

    def test_collateral_not_direct(self):
        report = audit(self.g, self.c, self.w, "R003")
        self.assertEqual([b["edge"] for b in report["blockers"]], ["E002", "E003", "E009"])

    def test_unknown_ref(self):
        self.g["edges"][0]["references"] = ["W999"]
        self.assertTrue(self.errors())

    def test_missing_endpoint(self):
        self.g["edges"][0]["target"] = "N999"
        self.assertTrue(self.errors())

    def test_disconnected_route(self):
        self.g["routes"][0]["edges"] = ["E006", "E007", "E008"]
        self.assertTrue(self.errors())

    def test_wrong_end(self):
        self.g["routes"][0]["end"] = "N007"
        self.assertTrue(self.errors())

    def test_duplicate_node(self):
        self.g["nodes"].append(self.g["nodes"][0].copy())
        self.assertTrue(self.errors())

    def test_no_textual_upgrade(self):
        self.g["edges"][0]["status"] = "documented"
        self.assertTrue(self.errors())

    def test_no_unrelated_documentary_upgrade(self):
        edge = self.g["edges"][4]
        edge["status"] = "documented"
        edge["references"] = ["C006"]
        self.assertTrue(self.errors())

    def test_attestation_requires_witness(self):
        self.g["edges"][0]["references"] = ["C003"]
        self.assertTrue(self.errors())

    def test_documented_requires_documented_claim(self):
        self.g["edges"][9]["references"] = ["C009"]
        self.assertTrue(self.errors())

    def test_missing_limitation(self):
        self.g["edges"][7]["limitation"] = ""
        self.assertTrue(self.errors())

    def test_unknown_route(self):
        with self.assertRaises(ValueError):
            audit(self.g, self.c, self.w, "R999")

    def test_malformed_graph(self):
        self.assertTrue(validate([], self.c, self.w))
        self.g["edges"][0]["target"] = []
        self.assertTrue(self.errors())

    def test_cycle(self):
        self.g["edges"].append({"id":"E012", "source":"N007", "target":"N001",
          "relation":"genealogical_gap", "status":"unresolved", "references":["C009"], "limitation":"Synthetic test."})
        self.g["routes"][0]["edges"] = ["E005","E007","E012","E005","E007","E008"]
        self.assertTrue(self.errors())

    def test_migration_is_not_parentage(self):
        report = audit(self.g, self.c, self.w, "R004")
        self.assertEqual(report["blockers"][0]["relation"], "participation")

    def test_group_not_parent(self):
        self.g["edges"][4]["target"] = "N007"
        self.assertTrue(self.errors())
