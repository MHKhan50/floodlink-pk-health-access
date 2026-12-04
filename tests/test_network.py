import math
import unittest

try:
    import numpy as np
    from floodlink_pk.network import access_summary, build_graph, haversine_m, km_by_class, network_distance_m, snap
    HAVE_SCI = True
except ImportError:  # numpy/scipy are optional: install with pip install -e ".[real]"
    HAVE_SCI = False


@unittest.skipUnless(HAVE_SCI, "needs numpy and scipy")
class NetworkTests(unittest.TestCase):
    def setUp(self):
        # Two roads meeting at (68.1, 25.0); a third road is a separate island.
        self.lines = [
            np.array([[68.0, 25.0], [68.05, 25.0], [68.1, 25.0]]),   # 0: west to junction
            np.array([[68.1, 25.0], [68.1, 25.1]]),                   # 1: junction to north
            np.array([[69.0, 26.0], [69.01, 26.0]]),                  # 2: island
        ]
        self.g = build_graph(self.lines)

    def test_haversine_one_degree_of_latitude(self):
        self.assertAlmostEqual(float(haversine_m(68, 25, 68, 26)) / 1000, 111.19, delta=0.1)

    def test_shared_vertex_joins_roads(self):
        self.assertEqual(self.g.n_nodes, 6)       # 3 + 1 new + 2 on the island
        self.assertEqual(len(self.g.edges), 4)    # 2 + 1 + 1 straight pieces
        self.assertEqual(sorted(set(self.g.line_id.tolist())), [0, 1, 2])

    def test_distances_and_closure(self):
        hosp = snap(np.array([[68.0, 25.0]]), self.g, max_m=50)[0]
        north = snap(np.array([[68.1, 25.1]]), self.g, max_m=50)[0]
        island = snap(np.array([[69.0, 26.0]]), self.g, max_m=50)[0]
        d = network_distance_m(self.g, [hosp])
        expected = float(haversine_m(68.0, 25.0, 68.1, 25.0) + haversine_m(68.1, 25.0, 68.1, 25.1))
        self.assertAlmostEqual(d[north], expected, delta=1.0)
        self.assertTrue(math.isinf(d[island]))
        closed = self.g.line_id == 1  # flood the road to the north
        d2 = network_distance_m(self.g, [hosp], closed)
        self.assertTrue(math.isinf(d2[north]))
        s = access_summary(d, d2, np.array([north, island]), limits_km=(25,))
        self.assertEqual(s["demand_points"], 2)
        self.assertEqual(s["reachable_before"], 1)
        self.assertEqual(s["cut_off"], 1)
        self.assertEqual(s["cut_off_share"], 1.0)

    def test_snap_rejects_far_points(self):
        far = snap(np.array([[70.0, 27.0]]), self.g, max_m=2000)
        self.assertEqual(int(far[0]), -1)

    def test_km_by_class(self):
        closed = self.g.line_id == 1
        rows = km_by_class(self.g, ["primary", "track", "primary"], closed)
        by = {r["road_class"]: r for r in rows}
        self.assertAlmostEqual(by["track"]["flooded_share"], 1.0)
        self.assertEqual(by["primary"]["flooded_km"], 0.0)
        self.assertAlmostEqual(by["track"]["km"], 11.1, delta=0.1)      # 0.1 degree of latitude
        self.assertAlmostEqual(by["primary"]["km"], 10.1 + 1.0, delta=0.1)  # 0.1 degree of longitude at 25N, plus the island


if __name__ == "__main__":
    unittest.main()
