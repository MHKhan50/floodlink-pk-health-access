"""Road-network accessibility on real data (v0.2).

Everything here works on plain coordinate arrays, so it can be tested without GIS
libraries. The Kaggle notebook does the geometry (reading OpenStreetMap roads and
UNOSAT flood polygons, marking which road segments touch flood water) and then
calls these functions.

Requires numpy and scipy (optional extra ``floodlink-pk[real]``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

EARTH_RADIUS_M = 6_371_008.8


def haversine_m(lon1, lat1, lon2, lat2):
    """Great-circle distance in metres; works on scalars or numpy arrays."""
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_M * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


@dataclass
class RoadGraph:
    """An undirected road graph built from polylines.

    node_xy: (n, 2) lon/lat of each node
    edges:   (m, 2) node index pairs, one per straight piece of road
    length_m: (m,) length of each edge in metres
    line_id: (m,) index of the source polyline, to carry road class and flood flags
    """

    node_xy: np.ndarray
    edges: np.ndarray
    length_m: np.ndarray
    line_id: np.ndarray

    @property
    def n_nodes(self) -> int:
        return len(self.node_xy)


def build_graph(lines: Sequence[np.ndarray], decimals: int = 6) -> RoadGraph:
    """Split each polyline into its straight pieces and join pieces that share a vertex.

    OpenStreetMap roads share a vertex where they meet, so rounding coordinates to
    ``decimals`` places (about 0.1 m at 6 places) and merging equal vertices
    reconnects the network.
    """
    starts, ends, owners = [], [], []
    for i, coords in enumerate(lines):
        c = np.asarray(coords, dtype=float)[:, :2]
        if len(c) < 2:
            continue
        starts.append(c[:-1])
        ends.append(c[1:])
        owners.append(np.full(len(c) - 1, i, dtype=np.int64))
    if not starts:
        return RoadGraph(np.zeros((0, 2)), np.zeros((0, 2), dtype=np.int64), np.zeros(0), np.zeros(0, dtype=np.int64))
    a, b, owner = np.vstack(starts), np.vstack(ends), np.concatenate(owners)
    keys = np.round(np.vstack([a, b]), decimals)
    node_xy, inverse = np.unique(keys, axis=0, return_inverse=True)
    inverse = inverse.reshape(-1)
    u, v = inverse[: len(a)], inverse[len(a):]
    keep = u != v  # drop zero-length pieces
    u, v, owner = u[keep], v[keep], owner[keep]
    length = haversine_m(node_xy[u, 0], node_xy[u, 1], node_xy[v, 0], node_xy[v, 1])
    return RoadGraph(node_xy, np.stack([u, v], axis=1).astype(np.int64), length, owner)


def network_distance_m(graph: RoadGraph, sources: Iterable[int], closed: np.ndarray | None = None) -> np.ndarray:
    """Shortest road distance from every node to the nearest source node (inf if unreachable)."""
    sources = np.unique(np.asarray(list(sources), dtype=np.int64))
    n = graph.n_nodes
    if len(sources) == 0 or n == 0:
        return np.full(n, np.inf)
    open_ = np.ones(len(graph.edges), dtype=bool) if closed is None else ~np.asarray(closed, dtype=bool)
    u, v, w = graph.edges[open_, 0], graph.edges[open_, 1], graph.length_m[open_]
    # Two directed copies make the graph undirected; a tiny weight keeps zero-length edges stored.
    w = np.maximum(w, 1e-6)
    m = csr_matrix((np.concatenate([w, w]), (np.concatenate([u, v]), np.concatenate([v, u]))), shape=(n, n))
    return dijkstra(m, directed=True, indices=sources, min_only=True)


def snap(points_xy: np.ndarray, graph: RoadGraph, max_m: float) -> np.ndarray:
    """Index of the nearest graph node for each point, or -1 if it is more than ``max_m`` away."""
    points_xy = np.asarray(points_xy, dtype=float).reshape(-1, 2)
    if graph.n_nodes == 0 or len(points_xy) == 0:
        return np.full(len(points_xy), -1, dtype=np.int64)
    # Search in a locally scaled lon/lat space, then confirm with the exact distance.
    lat0 = np.radians(np.mean(graph.node_xy[:, 1]))
    scale = np.array([np.cos(lat0), 1.0])
    _, idx = cKDTree(graph.node_xy * scale).query(points_xy * scale)
    d = haversine_m(points_xy[:, 0], points_xy[:, 1], graph.node_xy[idx, 0], graph.node_xy[idx, 1])
    return np.where(d <= max_m, idx, -1).astype(np.int64)


def access_summary(before_m: np.ndarray, after_m: np.ndarray, demand: np.ndarray, limits_km: Sequence[float] = (10, 25)) -> Dict[str, float]:
    """Compare access to the nearest facility for the demand nodes before and after closures."""
    demand = np.asarray(demand, dtype=np.int64)
    demand = demand[demand >= 0]
    out: Dict[str, float] = {"demand_points": int(len(demand))}
    if len(demand) == 0:
        return out
    b, a = before_m[demand], after_m[demand]
    reach_b, reach_a = np.isfinite(b), np.isfinite(a)
    out["reachable_before"] = int(reach_b.sum())
    out["reachable_after"] = int(reach_a.sum())
    out["cut_off"] = int((reach_b & ~reach_a).sum())
    out["cut_off_share"] = float(out["cut_off"] / max(1, out["reachable_before"]))
    both = reach_b & reach_a
    extra_km = (a[both] - b[both]) / 1000.0
    out["median_extra_km"] = float(np.median(extra_km)) if both.any() else float("nan")
    out["share_longer_trip"] = float((extra_km > 0.5).mean()) if both.any() else float("nan")
    for km in limits_km:
        out[f"within_{int(km)}km_before"] = int((b <= km * 1000).sum())
        out[f"within_{int(km)}km_after"] = int((a <= km * 1000).sum())
    return out


def km_by_class(graph: RoadGraph, line_class: Sequence[str], closed: np.ndarray) -> List[Dict[str, float]]:
    """Road length and flooded length per road class, longest first."""
    classes = np.asarray(line_class, dtype=object)[graph.line_id]
    rows = []
    for c in sorted(set(classes.tolist())):
        sel = classes == c
        total = graph.length_m[sel].sum() / 1000.0
        flooded = graph.length_m[sel & closed].sum() / 1000.0
        rows.append({"road_class": c, "km": round(float(total), 1), "flooded_km": round(float(flooded), 1),
                     "flooded_share": round(float(flooded / total), 4) if total else 0.0})
    return sorted(rows, key=lambda r: -r["km"])
