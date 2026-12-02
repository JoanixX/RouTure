"""Validated single-closure evaluation with bounded, provenance-aware caching."""

from __future__ import annotations

import json
import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from routure.data.snapshot import SnapshotRepository, file_hash, fingerprint
from routure.services.results import ScenarioResult


class ClosureRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    kind: Literal["node", "segment"]
    target_id: str = Field(min_length=1, max_length=32)


class ScenarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    dataset_version: str = Field(min_length=1, max_length=80)
    area_id: str = Field(min_length=1, max_length=32)
    closure: ClosureRequest


class UnknownTargetError(LookupError):
    """The dataset, area, or closure target does not exist."""


def implementation_fingerprint() -> str:
    package = Path(__file__).resolve().parents[1]
    return fingerprint({
        path.relative_to(package).as_posix(): file_hash(path)
        for directory in ("domain", "data", "services")
        for path in sorted((package / directory).glob("*.py"))
    })


class ScenarioService:
    def __init__(self, repository: SnapshotRepository, cache_size: int = 128):
        if not 0 <= cache_size <= 128:
            raise ValueError("Cache size must be between 0 and 128 entries.")
        self.repository = repository
        self.engine_fingerprint = implementation_fingerprint()
        self._cache_size = cache_size
        self._cache: OrderedDict[str, str] = OrderedDict()
        self._cache_lock = threading.Lock()

    def evaluate(self, request: ScenarioRequest) -> dict:
        started = time.perf_counter()
        if request.dataset_version != self.repository.dataset_version:
            raise UnknownTargetError("Unknown dataset version.")
        try:
            resources = self.repository.area(request.area_id)
        except KeyError as error:
            raise UnknownTargetError("Unknown area.") from error
        network, panel = resources.network, resources.panel
        removed, closed = (), ()
        target = request.closure.target_id
        if request.closure.kind == "node":
            try:
                node = int(target)
            except ValueError as error:
                raise UnknownTargetError("Unknown node target.") from error
            if str(node) != target or node not in network.index:
                raise UnknownTargetError("Unknown node target.")
            removed = (node,)
        else:
            segment = next((segment for segment in network.segments if segment.id == target), None)
            if segment is None:
                raise UnknownTargetError("Unknown physical-segment target.")
            closed = segment.arcs
        identity = {
            "dataset_fingerprint": self.repository.dataset_fingerprint,
            "panel_fingerprint": resources.panel_fingerprint,
            "engine_fingerprint": self.engine_fingerprint,
            "area_id": request.area_id,
            "closure": request.closure.model_dump(),
        }
        scenario_id = fingerprint(identity)
        with self._cache_lock:
            cached = self._cache.get(scenario_id)
            if cached is not None:
                self._cache.move_to_end(scenario_id)
        if cached is not None:
            result = json.loads(cached)
            result["cache_hit"] = True
            result["calculation_seconds"] = time.perf_counter() - started
            return result

        state = network.matrix(removed, closed)
        targets = tuple(sorted(set(panel.destinations).union(*resources.facilities.values())))
        target_index = {node: index for index, node in enumerate(targets)}
        distances = network.distances_in_state(panel.origins, targets, state)
        od_distances = distances[:, [target_index[node] for node in panel.destinations]]
        baseline = {**network.components(), **panel.evaluate(panel.baseline)}
        metrics = {**network.components_in_state(state), **panel.evaluate(od_distances, removed)}
        facilities = {}
        for kind, ids in resources.facilities.items():
            if not ids:
                facilities[kind] = {
                    "facility_count": 0, "origin_count": len(panel.origins),
                    "reachable_origins": None, "reachable_fraction": None,
                    "distance_median_m": None, "baseline_reachable_origins": None,
                    "unavailable_reason": "No mapped facilities exist for this type.",
                }
                continue
            best = distances[:, [target_index[node] for node in ids]].min(axis=1)
            reachable = np.isfinite(best)
            initial_best = network.distances(panel.origins, ids).min(axis=1)
            facilities[kind] = {
                "facility_count": len(ids), "origin_count": len(panel.origins),
                "reachable_origins": int(reachable.sum()), "reachable_fraction": float(reachable.mean()),
                "distance_median_m": float(np.median(best[reachable])) if reachable.any() else None,
                "baseline_reachable_origins": int(np.isfinite(initial_best).sum()),
                "unavailable_reason": None,
            }
        result = {
            "scenario_fingerprint": scenario_id, **identity,
            "dataset_version": request.dataset_version,
            "panel_version": resources.panel_version,
            "baseline": baseline, "metrics": metrics, "facilities": facilities,
            "warnings": list(resources.warnings), "cache_hit": False,
            "calculation_seconds": time.perf_counter() - started,
        }
        result = ScenarioResult.model_validate(result).model_dump()
        serialized = json.dumps(result, sort_keys=True, allow_nan=False)
        if self._cache_size:
            with self._cache_lock:
                self._cache[scenario_id] = serialized
                self._cache.move_to_end(scenario_id)
                while len(self._cache) > self._cache_size:
                    self._cache.popitem(last=False)
        result["calculation_seconds"] = time.perf_counter() - started
        return result
