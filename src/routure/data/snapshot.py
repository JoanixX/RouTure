"""Load GraphML and OD artifacts without importing acquisition or UI packages."""

from __future__ import annotations

import ast
import hashlib
import json
import threading
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType

import networkx as nx
import numpy as np
from shapely import from_wkt

from routure.domain import ODPanel, RoadNetwork


def fingerprint(value) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class SnapshotError(ValueError):
    """Frozen artifacts are absent, invalid, or incompatible."""


def load_graph(path: Path) -> nx.MultiDiGraph:
    graph = nx.read_graphml(path, node_type=int, edge_key_type=int, force_multigraph=True)
    if not graph.is_directed():
        raise SnapshotError("The snapshot graph must preserve directions.")
    for _, attributes in graph.nodes(data=True):
        for name in ("x", "y"):
            if name in attributes:
                attributes[name] = float(attributes[name])
    for _, _, attributes in graph.edges(data=True):
        attributes["length"] = float(attributes["length"])
        if isinstance(attributes.get("geometry"), str):
            attributes["geometry"] = from_wkt(attributes["geometry"])
        if isinstance(attributes.get("osmid"), str):
            raw = attributes["osmid"]
            attributes["osmid"] = ast.literal_eval(raw) if raw.startswith("[") else raw
    return graph


@dataclass(frozen=True)
class AreaResources:
    area_id: str
    network: RoadNetwork
    panel: ODPanel
    panel_fingerprint: str
    panel_version: str
    facilities: MappingProxyType
    warnings: tuple[str, ...]


class SnapshotRepository:
    """Validate artifact hashes before exposing lazily loaded area resources."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self._resources = {}
        self._lock = threading.RLock()
        try:
            self._manifest = json.loads((self.root / "data/dataset.json").read_text(encoding="utf-8"))
            if type(self._manifest["schema_version"]) is not int or self._manifest["schema_version"] != 1:
                raise SnapshotError("Unsupported dataset schema version.")
            for field in ("dataset_version", "source_repository", "license", "crs"):
                if not isinstance(self._manifest[field], str) or not self._manifest[field]:
                    raise SnapshotError(f"Invalid manifest field: {field}")
            if not isinstance(self._manifest["areas"], dict) or not self._manifest["areas"]:
                raise SnapshotError("The area catalog must be a nonempty mapping.")
            self.dataset_version = self._manifest["dataset_version"]
            files = self._manifest["files"]
            if not isinstance(files, dict) or not files:
                raise SnapshotError("The artifact manifest is empty.")
            for relative_path, expected in files.items():
                if not isinstance(relative_path, str) or not isinstance(expected, str):
                    raise SnapshotError("Artifact paths and hashes must be strings.")
                if file_hash(self.path(relative_path)) != expected:
                    raise SnapshotError(f"Artifact hash mismatch: {relative_path}")
            for area in self._manifest["areas"].values():
                if not isinstance(area, dict) or not isinstance(area["panel_version"], str):
                    raise SnapshotError("Area definitions require a panel version and artifact paths.")
                for name in ("graph_path", "panel_path", "facilities_path"):
                    if area[name] not in files:
                        raise SnapshotError(f"Area references an unverified artifact: {name}")
            self.dataset_fingerprint = fingerprint(self._manifest)
        except (OSError, KeyError, json.JSONDecodeError, TypeError) as error:
            raise SnapshotError("The dataset manifest or a required artifact is unavailable or invalid.") from error

    def path(self, relative_path: str) -> Path:
        path = (self.root / relative_path).resolve()
        if not path.is_relative_to(self.root):
            raise SnapshotError("An artifact path escapes the dataset root.")
        return path

    @property
    def areas(self) -> tuple[str, ...]:
        return tuple(sorted(self._manifest["areas"]))

    def describe(self) -> dict:
        return {
            "dataset_version": self.dataset_version,
            "dataset_fingerprint": self.dataset_fingerprint,
            "areas": list(self.areas),
            "source_repository": self._manifest["source_repository"],
            "license": self._manifest["license"],
            "attribution": "© OpenStreetMap contributors",
            "crs": self._manifest["crs"],
        }

    def area(self, area_id: str) -> AreaResources:
        if area_id not in self.areas:
            raise KeyError(area_id)
        with self._lock:
            if area_id in self._resources:
                return self._resources[area_id]
            config = self._manifest["areas"][area_id]
            try:
                network = RoadNetwork(load_graph(self.path(config["graph_path"])))
                panel_data = json.loads(self.path(config["panel_path"]).read_text(encoding="utf-8"))
                baseline = np.array([
                    [np.inf if value is None else value for value in row] for row in panel_data["baseline"]
                ])
                panel = ODPanel(tuple(panel_data["origins"]), tuple(panel_data["destinations"]), baseline)
                recomputed = network.distances(panel.origins, panel.destinations)
                if not np.allclose(recomputed, panel.baseline, rtol=1e-10, atol=1e-9):
                    raise SnapshotError("The OD baseline does not correspond to the graph.")
                facilities_data = json.loads(self.path(config["facilities_path"]).read_text(encoding="utf-8"))
                facilities = {}
                warnings = ["Structural distance model; observed traffic and travel times are unavailable."]
                for kind in ("hospital", "police"):
                    selected = [row for row in facilities_data if row["kind"] == kind]
                    ids = tuple(sorted({int(row["node_id"]) for row in selected}))
                    if not set(ids).issubset(network.index):
                        raise SnapshotError("A facility is mapped to an unknown graph node.")
                    facilities[kind] = ids
                    if not ids:
                        warnings.append(f"No mapped {kind} facilities are available.")
                    if any(row["snap_distance_m"] > 100 for row in selected):
                        warnings.append(f"Some {kind} facilities are mapped more than 100 m from a graph node.")
                warnings.append("Facility entrances, operations, and capacity have not been verified.")
                resources = AreaResources(
                    area_id, network, panel, fingerprint(panel.serialize()), config["panel_version"],
                    MappingProxyType(facilities), tuple(warnings),
                )
            except (OSError, KeyError, TypeError, ValueError) as error:
                raise SnapshotError(f"Area resources are incompatible: {area_id}") from error
            self._resources[area_id] = resources
            return resources
