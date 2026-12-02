"""Directed shortest paths with explicit closure masks and parallel alternatives."""

from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass
from functools import cached_property
from types import MappingProxyType
from typing import Iterable

import networkx as nx
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from shapely.geometry import LineString

Arc = tuple[int, int, int]


@dataclass(frozen=True)
class PhysicalSegment:
    id: str
    arcs: tuple[Arc, ...]


class RoadNetwork:
    """Own an isolated graph snapshot; each evaluation builds local closure state."""

    def __init__(self, graph: nx.MultiDiGraph):
        if not isinstance(graph, nx.MultiDiGraph) or not graph:
            raise ValueError("A nonempty directed multigraph is required.")
        if any(isinstance(node, bool) or not isinstance(node, int) for node in graph):
            raise ValueError("Node identifiers must be integers.")
        self._graph = nx.freeze(copy.deepcopy(graph))
        self.nodes = tuple(sorted(graph))
        self.index = MappingProxyType({node: position for position, node in enumerate(self.nodes)})
        self.size = len(self.nodes)
        self._arcs = tuple(sorted(self._graph.edges(keys=True)))
        self._arc_set = frozenset(self._arcs)
        for u, v, key in self._arcs:
            weight = float(self._graph[u][v][key]["length"])
            if not np.isfinite(weight) or weight <= 0:
                raise ValueError(f"Edge {u}, {v}, {key} has an invalid length.")
        self._baseline_matrix, self._baseline_alive = self.matrix()

    def matrix(
        self, removed: Iterable[int] = (), closed_arcs: Iterable[Arc] = (),
    ) -> tuple[csr_matrix, np.ndarray]:
        removed_set = frozenset(removed)
        closed_set = frozenset(tuple(arc) for arc in closed_arcs)
        if not removed_set.issubset(self.index):
            raise ValueError("A removed node does not belong to the network.")
        if not closed_set.issubset(self._arc_set):
            raise ValueError("A closed arc does not belong to the network.")
        alive = np.ones(self.size, dtype=bool)
        for node in removed_set:
            alive[self.index[node]] = False
        best = {}
        for u, v, key in self._arcs:
            if u in removed_set or v in removed_set or (u, v, key) in closed_set:
                continue
            pair = (self.index[u], self.index[v])
            length = float(self._graph[u][v][key]["length"])
            best[pair] = min(length, best.get(pair, np.inf))
        rows = np.array([pair[0] for pair in best], dtype=np.int32)
        columns = np.array([pair[1] for pair in best], dtype=np.int32)
        matrix = csr_matrix((list(best.values()), (rows, columns)), shape=(self.size, self.size))
        return matrix, alive

    def distances(
        self, origins: Iterable[int], destinations: Iterable[int],
        removed: Iterable[int] = (), closed_arcs: Iterable[Arc] = (),
    ) -> np.ndarray:
        removed, closed_arcs = tuple(removed), tuple(closed_arcs)
        state = self.matrix(removed, closed_arcs) if removed or closed_arcs else (
            self._baseline_matrix, self._baseline_alive,
        )
        return self.distances_in_state(origins, destinations, state)

    def distances_in_state(
        self, origins: Iterable[int], destinations: Iterable[int], state: tuple[csr_matrix, np.ndarray],
    ) -> np.ndarray:
        matrix, alive = state
        try:
            oi = np.array([self.index[node] for node in origins], dtype=np.int32)
            di = np.array([self.index[node] for node in destinations], dtype=np.int32)
        except KeyError as error:
            raise ValueError("An OD endpoint does not belong to the network.") from error
        if not len(oi) or not len(di):
            raise ValueError("Origin and destination lists must be nonempty.")
        distances = dijkstra(matrix, directed=True, indices=oi)[:, di]
        distances[~alive[oi], :] = np.inf
        distances[:, ~alive[di]] = np.inf
        return distances

    def components(
        self, removed: Iterable[int] = (), closed_arcs: Iterable[Arc] = (),
    ) -> dict[str, float | int]:
        return self.components_in_state(self.matrix(removed, closed_arcs))

    def components_in_state(self, state: tuple[csr_matrix, np.ndarray]) -> dict[str, float | int]:
        matrix, alive = state
        result = {}
        for connection, label in (("strong", "scc"), ("weak", "wcc")):
            _, labels = connected_components(matrix, directed=True, connection=connection)
            sizes = np.bincount(labels[alive]) if alive.any() else np.array([], dtype=int)
            result[f"{label}_fraction"] = float(sizes.max() / self.size) if sizes.size else 0.0
            result[f"{label}_count"] = int(np.count_nonzero(sizes))
        return result

    @cached_property
    def segments(self) -> tuple[PhysicalSegment, ...]:
        groups = {}
        for u, v, key in self._arcs:
            data = self._graph[u][v][key]
            geometry = data.get("geometry")
            if geometry is None:
                try:
                    geometry = LineString([
                        (self._graph.nodes[node]["x"], self._graph.nodes[node]["y"]) for node in (u, v)
                    ])
                except KeyError as error:
                    raise ValueError("Physical-segment grouping requires geometry or node coordinates.") from error
            osm_ids = data.get("osmid", [])
            if not isinstance(osm_ids, list):
                osm_ids = [osm_ids]
            identity = (min(u, v), max(u, v), tuple(sorted(str(value) for value in osm_ids)),
                        geometry.normalize().wkb_hex)
            groups.setdefault(identity, []).append((u, v, key))
        segments = []
        for identity, arcs in groups.items():
            canonical = json.dumps([identity, sorted(arcs)], separators=(",", ":"))
            segment_id = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]
            segments.append(PhysicalSegment(segment_id, tuple(sorted(arcs))))
        if len({segment.id for segment in segments}) != len(segments):
            raise ValueError("Physical-segment identifier collision.")
        return tuple(sorted(segments, key=lambda segment: segment.id))
