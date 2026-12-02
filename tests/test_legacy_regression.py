"""Compare migrated calculations with the original frozen case-study outputs."""

import json
from pathlib import Path

import numpy as np

from routure.data import SnapshotRepository
from routure.services import ScenarioRequest, ScenarioService


def test_all_112_published_closures_reproduce_with_the_new_service():
    root = Path(__file__).resolve().parents[1]
    repository = SnapshotRepository(root)
    service = ScenarioService(repository)
    cases = json.loads((root / "tests/fixtures/legacy-cases.json").read_text(encoding="utf-8"))["cases"]
    segment_maps = {}
    for case in cases:
        area = case["area_id"]
        kind = case["kind"]
        if kind == "edge":
            if area not in segment_maps:
                segment_maps[area] = {
                    frozenset(segment.arcs): segment.id
                    for segment in repository.area(area).network.segments
                }
            target = segment_maps[area][frozenset(tuple(arc) for arc in case["arcs"])]
        else:
            target = case["target_id"]
        request = ScenarioRequest.model_validate({
            "dataset_version": repository.dataset_version, "area_id": area,
            "closure": {"kind": "segment" if kind == "edge" else "node", "target_id": target},
        })
        result = service.evaluate(request)
        for metric, expected in case["expected"].items():
            if expected is None:
                assert result["metrics"][metric] is None
            else:
                np.testing.assert_allclose(result["metrics"][metric], expected, rtol=1e-10, atol=1e-9,
                                           err_msg=f"{area}: {kind} {target}: {metric}")
