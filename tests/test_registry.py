import copy
import json
import unittest
from pathlib import Path
from phidesposyni.__main__ import validate

class RegistryTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1] / "data"
        self.sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
        self.claims = json.loads((root / "claims.json").read_text(encoding="utf-8"))

    def test_seed(self):
        self.assertEqual(validate(self.sources, self.claims), [])

    def test_duplicate_source(self):
        self.sources.append(copy.deepcopy(self.sources[0]))
        self.assertTrue(validate(self.sources, self.claims))

    def test_unknown_reference(self):
        self.claims[0]["support"] = ["S999"]
        self.assertTrue(validate(self.sources, self.claims))

    def test_documented_requires_support(self):
        self.claims[2]["status"] = "documented"
        self.assertTrue(validate(self.sources, self.claims))

    def test_dispute_requires_challenge(self):
        self.claims[4]["challenge"] = []
        self.assertTrue(validate(self.sources, self.claims))

    def test_bad_status(self):
        self.claims[0]["status"] = "proven_by_legend"
        self.assertTrue(validate(self.sources, self.claims))

    def test_missing_limitation(self):
        self.sources[0]["limitation"] = ""
        self.assertTrue(validate(self.sources, self.claims))

    def test_unresolved_chain(self):
        claim = next(c for c in self.claims if c["id"] == "C009")
        self.assertEqual(claim["status"], "unverified")
