import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import networkx as nx
import pytest
from pydantic import ValidationError

from routure.data import SnapshotRepository
from routure.data.snapshot import SnapshotError, file_hash
from routure.services import ScenarioRequest, ScenarioService
from routure.services.scenarios import UnknownTargetError


@pytest.fixture
def snapshot_root(tmp_path):
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    graph = nx.MultiDiGraph()
    for node in range(3):
        graph.add_node(node, x=float(node), y=0.0)
    for u, v in ((0, 1), (1, 2)):
        graph.add_edge(u, v, length=10.0, osmid=100 + u)
        graph.add_edge(v, u, length=10.0, osmid=100 + u)
    nx.write_graphml(graph, raw / "network.graphml")
    (raw / "panel.json").write_text(json.dumps({
        "origins": [0, 1], "destinations": [2], "baseline": [[20], [10]],
    }))
    (raw / "facilities.json").write_text(json.dumps([
        {"kind": "hospital", "node_id": "2", "snap_distance_m": 2.0},
    ]))
    manifest = {
        "schema_version": 1, "dataset_version": "test-snapshot",
        "source_repository": "https://example.com/source", "license": "ODbL-1.0", "crs": "EPSG:32718",
        "files": {path.relative_to(tmp_path).as_posix(): file_hash(path) for path in raw.iterdir()},
        "areas": {"combined": {
            "graph_path": "data/raw/network.graphml", "panel_path": "data/raw/panel.json",
            "facilities_path": "data/raw/facilities.json", "panel_version": "test-panel",
        }},
    }
    (tmp_path / "data/dataset.json").write_text(json.dumps(manifest))
    return tmp_path


def request(target="1", kind="node", **overrides):
    return ScenarioRequest.model_validate({
        "dataset_version": "test-snapshot", "area_id": "combined",
        "closure": {"kind": kind, "target_id": target}, **overrides,
    })


def test_node_evaluation_is_strict_json_with_missing_facility_reason(snapshot_root):
    service = ScenarioService(SnapshotRepository(snapshot_root))
    result = service.evaluate(request())
    assert result["metrics"]["efficiency_ratio"] == 0
    assert result["metrics"]["od_lost"] == 2
    assert result["metrics"]["detour_p90"] is None
    assert result["facilities"]["police"]["reachable_fraction"] is None
    assert result["facilities"]["police"]["unavailable_reason"]
    assert result["facilities"]["hospital"]["baseline_reachable_origins"] == 2
    assert result["facilities"]["hospital"]["reachable_origins"] == 0
    json.dumps(result, allow_nan=False)


def test_cache_returns_isolated_values_and_evicts_old_entries(snapshot_root):
    service = ScenarioService(SnapshotRepository(snapshot_root), cache_size=1)
    first = service.evaluate(request("0"))
    cached = service.evaluate(request("0"))
    assert not first["cache_hit"] and cached["cache_hit"]
    assert first["scenario_fingerprint"] == cached["scenario_fingerprint"]
    cached["metrics"]["efficiency_ratio"] = 999
    assert service.evaluate(request("0"))["metrics"]["efficiency_ratio"] != 999
    service.evaluate(request("2"))
    assert not service.evaluate(request("0"))["cache_hit"]


@pytest.mark.parametrize("overrides", [{"dataset_version": "unknown"}, {"area_id": "unknown"}])
def test_unknown_versions_and_areas_are_explicit(snapshot_root, overrides):
    with pytest.raises(UnknownTargetError):
        ScenarioService(SnapshotRepository(snapshot_root)).evaluate(request(**overrides))


@pytest.mark.parametrize("target", ["999", "../network.graphml", "01", "1.0"])
def test_unknown_and_noncanonical_node_targets_are_rejected(snapshot_root, target):
    with pytest.raises(UnknownTargetError):
        ScenarioService(SnapshotRepository(snapshot_root)).evaluate(request(target))


def test_request_contract_rejects_extra_fields_and_numeric_identifiers():
    with pytest.raises(ValidationError):
        ScenarioRequest.model_validate({
            "dataset_version": "test-snapshot", "area_id": "combined", "sample_size": 10000,
            "closure": {"kind": "node", "target_id": "1"},
        })
    with pytest.raises(ValidationError):
        request(1)
    with pytest.raises(ValidationError):
        request(kind="multiple")


def test_physical_segment_and_unknown_segment(snapshot_root):
    repository = SnapshotRepository(snapshot_root)
    segment = next(segment for segment in repository.area("combined").network.segments if (1, 2, 0) in segment.arcs)
    service = ScenarioService(repository)
    assert service.evaluate(request(segment.id, "segment"))["metrics"]["od_reachable"] == 0
    with pytest.raises(UnknownTargetError):
        service.evaluate(request("unknown", "segment"))


def test_tampered_artifact_is_rejected(snapshot_root):
    with (snapshot_root / "data/raw/panel.json").open("a") as stream:
        stream.write(" ")
    with pytest.raises(SnapshotError, match="hash mismatch"):
        SnapshotRepository(snapshot_root)


def test_manifest_cannot_escape_root_or_reference_unverified_assets(snapshot_root):
    path = snapshot_root / "data/dataset.json"
    manifest = json.loads(path.read_text())
    manifest["files"]["../outside.json"] = "bad"
    path.write_text(json.dumps(manifest))
    with pytest.raises(SnapshotError, match="escapes"):
        SnapshotRepository(snapshot_root)
    manifest["files"].pop("../outside.json")
    manifest["areas"]["combined"]["graph_path"] = "data/raw/not-verified.graphml"
    path.write_text(json.dumps(manifest))
    with pytest.raises(SnapshotError, match="unverified"):
        SnapshotRepository(snapshot_root)


def test_valid_hash_does_not_hide_incompatible_panel(snapshot_root):
    panel_path = snapshot_root / "data/raw/panel.json"
    panel = json.loads(panel_path.read_text())
    panel["baseline"][0][0] = 21
    panel_path.write_text(json.dumps(panel))
    manifest_path = snapshot_root / "data/dataset.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["files"]["data/raw/panel.json"] = file_hash(panel_path)
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(SnapshotError, match="incompatible"):
        SnapshotRepository(snapshot_root).area("combined")


def test_concurrent_service_scenarios_equal_sequential_results(snapshot_root):
    service = ScenarioService(SnapshotRepository(snapshot_root), cache_size=0)
    requests = [request(str(node)) for node in (0, 1, 2, 0)]
    expected = [service.evaluate(item) for item in requests]
    with ThreadPoolExecutor(max_workers=4) as executor:
        actual = list(executor.map(service.evaluate, requests))
    for first, second in zip(expected, actual):
        assert first["metrics"] == second["metrics"]
        assert first["scenario_fingerprint"] == second["scenario_fingerprint"]
    assert service.evaluate(request("0"))["baseline"]["efficiency_ratio"] == 1


def test_real_snapshot_loader_keeps_research_and_ui_imports_out_of_runtime():
    import subprocess
    import sys
    run = subprocess.run([
        sys.executable, "-c",
        "from pathlib import Path; from routure.data import SnapshotRepository; import sys; "
        "r=SnapshotRepository(Path('.')); r.area('surco'); "
        "assert not {'osmnx','streamlit','geopandas'} & set(sys.modules)",
    ], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
