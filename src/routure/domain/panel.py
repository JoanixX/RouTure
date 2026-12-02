"""Fixed OD universes with explicit unreachable and removed-endpoint accounting."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .network import RoadNetwork


@dataclass(frozen=True)
class ODPanel:
    origins: tuple[int, ...]
    destinations: tuple[int, ...]
    baseline: np.ndarray

    def __post_init__(self):
        origins, destinations = tuple(self.origins), tuple(self.destinations)
        baseline = np.array(self.baseline, dtype=float, copy=True)
        if baseline.shape != (len(origins), len(destinations)):
            raise ValueError("Baseline dimensions do not match the OD lists.")
        if len(set(origins)) != len(origins) or len(set(destinations)) != len(destinations):
            raise ValueError("An OD list contains duplicate endpoints.")
        if np.isnan(baseline).any() or (baseline < 0).any():
            raise ValueError("Baseline distances must be nonnegative or positive infinity.")
        self_pairs = np.equal.outer(origins, destinations)
        valid = np.isfinite(baseline) & (baseline > 0) & ~self_pairs
        if not valid.any():
            raise ValueError("No initially reachable nonself OD pairs exist.")
        baseline.flags.writeable = False
        valid.flags.writeable = False
        object.__setattr__(self, "origins", origins)
        object.__setattr__(self, "destinations", destinations)
        object.__setattr__(self, "baseline", baseline)
        object.__setattr__(self, "valid", valid)
        object.__setattr__(self, "initial_efficiency", float(np.mean(1 / baseline[valid])))

    @classmethod
    def sample(cls, network: RoadNetwork, seed: int = 42, n_origins: int = 96, n_destinations: int = 64):
        if n_origins < 1 or n_destinations < 1:
            raise ValueError("OD sample sizes must be positive.")
        rng = np.random.default_rng(seed)
        origins = tuple(int(node) for node in rng.choice(network.nodes, min(n_origins, network.size), replace=False))
        destinations = tuple(int(node) for node in rng.choice(
            network.nodes, min(n_destinations, network.size), replace=False,
        ))
        return cls(origins, destinations, network.distances(origins, destinations))

    def evaluate(self, distances: np.ndarray, removed: tuple[int, ...] = ()) -> dict:
        distances = np.asarray(distances, dtype=float)
        if distances.shape != self.baseline.shape:
            raise ValueError("Scenario distance dimensions do not match the baseline.")
        current = distances[self.valid]
        if np.isnan(current).any() or (current <= 0).any():
            raise ValueError("Evaluated nonself distances must be positive or positive infinity.")
        baseline = self.baseline[self.valid]
        reachable = np.isfinite(current)
        inverse = np.zeros_like(current)
        inverse[reachable] = 1 / current[reachable]
        detours = current[reachable] / baseline[reachable] - 1
        endpoint_mask = np.logical_or.outer(np.isin(self.origins, removed), np.isin(self.destinations, removed))
        endpoint_losses = int(np.count_nonzero(endpoint_mask[self.valid] & ~reachable))
        lost = int(np.count_nonzero(~reachable))
        efficiency = float(inverse.mean() / self.initial_efficiency)
        return {
            "efficiency_ratio": efficiency,
            "efficiency_loss": 1 - efficiency,
            "od_reachable": float(reachable.mean()),
            "od_count": int(current.size),
            "od_surviving": int(reachable.sum()),
            "od_lost": lost,
            "lost_closed_endpoint_pairs": endpoint_losses,
            "lost_surviving_endpoint_pairs": lost - endpoint_losses,
            "detour_median": float(np.median(detours)) if detours.size else None,
            "detour_p90": float(np.quantile(detours, .9)) if detours.size else None,
        }

    def serialize(self) -> dict:
        return {
            "origins": list(self.origins), "destinations": list(self.destinations),
            "baseline": [[float(value) if np.isfinite(value) else None for value in row] for row in self.baseline],
            "initially_reachable_pairs": int(self.valid.sum()),
            "candidate_nonself_pairs": sum(u != v for u in self.origins for v in self.destinations),
        }
