import unittest
from phidesposyni.migrations import load, validate, project, svg
from phidesposyni.atlas import render, read

class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.data, self.claims, self.archives, self.cymru = load()

    def errors(self):
        return validate(self.data, self.claims, self.archives, self.cymru)

    def page(self):
        return render(*(read(n) for n in ("sources","claims","ancient_witnesses","relationship_graph","appalachia","founder","cymru")), migrations=self.data)

    def test_seed(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(len(self.data["routes"]), 7)
        self.assertEqual(len(self.data["places"]), 11)

    def test_unknown_endpoint(self):
        self.data["routes"][0]["to"] = "L999"
        self.assertTrue(self.errors())

    def test_unknown_ref(self):
        self.data["routes"][0]["references"] = ["Y999"]
        self.assertTrue(self.errors())

    def test_no_descent_upgrade(self):
        self.data["routes"][0]["individual_descent_established"] = True
        self.assertTrue(self.errors())

    def test_no_hypothesis_upgrade(self):
        self.data["routes"][-1]["status"] = "documented_movement"
        self.assertTrue(self.errors())

    def test_hypothesis_undated(self):
        self.data["routes"][-1]["date_ce"] = [100,100]
        self.assertTrue(self.errors())

    def test_hypothesis_requires_unresolved_claim(self):
        self.data["routes"][-1]["references"] = ["A001"]
        self.assertTrue(self.errors())

    def test_coordinate_range(self):
        self.data["places"][0]["lat"] = 200
        self.assertTrue(self.errors())

    def test_coordinate_boolean(self):
        self.data["places"][0]["lat"] = True
        self.assertTrue(self.errors())

    def test_coordinate_nan(self):
        self.data["places"][0]["lat"] = float("nan")
        self.assertTrue(self.errors())

    def test_duplicate_route(self):
        self.data["routes"].append(self.data["routes"][0].copy())
        self.assertTrue(self.errors())

    def test_projection(self):
        self.assertEqual(project({"lon":-95,"lat":65}), (40,30))
        self.assertEqual(project({"lon":45,"lat":-15}), (860,420))

    def test_svg(self):
        image = svg(self.data)
        self.assertEqual(image.count('data-route='), 7)
        self.assertIn('href="#M007"', image)
        self.assertIn('map-route hypothesis', image)

    def test_atlas(self):
        page = self.page()
        self.assertIn('id="migration"', page)
        self.assertIn('id="M007"', page)
        self.assertIn('id="migration-era"', page)
        self.assertIn('not actual itineraries', page)

    def test_no_javascript_required(self):
        page = self.page()
        for r in self.data["routes"]:
            self.assertIn('id="' + r["id"] + '"', page)
            self.assertIn(r["limitation"].replace("&","&amp;").replace("'","&#x27;"), page)

    def test_invalid_map_rejected(self):
        self.data["routes"][0]["references"] = []
        with self.assertRaises(ValueError): self.page()
