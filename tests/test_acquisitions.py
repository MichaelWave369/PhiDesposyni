import shutil
import tempfile
import unittest
from pathlib import Path
from phidesposyni.acquisitions import ROOT, load, verify, report

class AcquisitionTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.witnesses, self.archives = load()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "specimens"
        shutil.copytree(ROOT / "data" / "specimens", self.root)

    def check(self):
        return verify(self.rows,self.witnesses,self.archives,self.root)

    def test_seed(self):
        self.assertEqual(self.check(), [])
        self.assertEqual(len(self.rows),2)

    def test_report(self):
        r = report(self.rows,self.witnesses,self.archives,self.root)
        self.assertEqual(r["verified_excerpt_files"],2)
        self.assertEqual(r["original_document_images_acquired"],0)
        self.assertFalse(r["source_authenticity_certified"])
        self.assertFalse(r["biological_parentage_certified"])

    def test_tamper_same_size(self):
        path = self.root / "Q001.txt"
        payload = path.read_bytes()
        path.write_bytes(b"X" + payload[1:])
        self.assertTrue(self.check())

    def test_missing(self):
        (self.root / "Q001.txt").unlink()
        self.assertTrue(self.check())

    def test_wrong_digest(self):
        self.rows[0]["sha256"] = "0"*64
        self.assertTrue(self.check())

    def test_wrong_size(self):
        self.rows[0]["size"] += 1
        self.assertTrue(self.check())

    def test_boolean_size(self):
        self.rows[0]["size"] = True
        self.assertTrue(self.check())

    def test_traversal(self):
        self.rows[0]["path"] = "../Q001.txt"
        self.assertTrue(self.check())

    def test_symlink(self):
        path = self.root / "Q001.txt"
        other = self.root / "other.txt"
        path.rename(other)
        path.symlink_to(other)
        self.assertTrue(self.check())

    def test_duplicate_id(self):
        self.rows.append(self.rows[0].copy())
        self.assertTrue(self.check())

    def test_unknown_reference(self):
        self.rows[0]["reference"] = "W999"
        self.assertTrue(self.check())

    def test_reference_kind(self):
        self.rows[0]["reference"] = "A007"
        self.assertTrue(self.check())

    def test_unsafe_url(self):
        self.rows[0]["url"] = "javascript:alert(1)"
        self.assertTrue(self.check())

    def test_missing_rights(self):
        self.rows[0]["rights"] = ""
        self.assertTrue(self.check())

    def test_no_original_upgrade(self):
        self.rows[0]["review"] = "reviewed_original"
        self.assertTrue(self.check())

    def test_malformed(self):
        self.assertTrue(verify([None],self.witnesses,self.archives,self.root))
        self.assertTrue(verify({},self.witnesses,self.archives,self.root))
