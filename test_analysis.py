import unittest
from analyze import load, analyze


class Study(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = analyze(load())

    def test_camera_geometry(self):
        from geometry import verify
        self.assertEqual(verify(), 11)

    def test_design(self):
        self.assertEqual(len(self.rows), 30)
        self.assertEqual(sum(r["n"] for r in self.rows if r["subset"] == "all"), 1600)
        self.assertEqual([(r["family"], r["angle"], r["subset"]) for r in self.rows if not r["n"]],
                         [("yaw", 6, "both"), ("yaw", 10, "both")])

    def test_counts(self):
        for r in self.rows:
            for q in [r] + r["without"]:
                self.assertEqual(q["baseline"]-q["success"], q["lost"]-q["gained"])
                self.assertLessEqual(q["lost_outside"], q["lost"])
                if not q["n"]:
                    self.assertIsNone(q["delta_pp"])
        self.assertEqual(sum(r["holm"] < .05 for r in self.rows if r["n"]), 0)

    def test_main_contrasts(self):
        r = {(x["family"], x["angle"]): x for x in self.rows if x["subset"] == "all"}
        yaw, orbit = r["yaw", 10], r["orbit", -20]
        self.assertEqual((yaw["lost"], yaw["gained"], yaw["lost_outside"]), (17,4,16))
        self.assertAlmostEqual(yaw["holm"], .21592140197753906)
        self.assertAlmostEqual(yaw["without"][1]["delta_pp"], 100*2/180)
        self.assertEqual((orbit["lost"], orbit["gained"], orbit["lost_outside"]), (7,2,0))
        self.assertEqual(orbit["without"][1]["delta_pp"], 0)
