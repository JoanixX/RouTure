from concurrent.futures import ThreadPoolExecutor

import networkx as nx
import numpy as np
import pytest

from routure.domain import ODPanel, RoadNetwork


def line_graph():
    graph = nx.MultiDiGraph()
    for node in range(3):
        graph.add_node(node, x=float(node), y=0.0)
    for u, v in ((0, 1), (1, 2)):
        graph.add_edge(u, v, length=10.0, osmid=100 + u)
        graph.add_edge(v, u, length=10.0, osmid=100 + u)
    return graph


def test_parallel_closure_preserves_alternative_and_baseline():
    graph = line_graph()
    graph.add_edge(0, 1, length=30.0, osmid=999)
    network = RoadNetwork(graph)
    segment = next(item for item in network.segments if (0, 1, 0) in item.arcs)
    assert len(segment.arcs) == 2
    assert network.distances([0], [2], closed_arcs=segment.arcs)[0, 0] == 40
    assert network.distances([0], [2])[0, 0] == 20
    assert network.distances([0], [2], closed_arcs=[(0, 1, 1)])[0, 0] == 20


def test_fixed_denominator_and_endpoint_loss_accounting():
    network = RoadNetwork(line_graph())
    panel = ODPanel((0, 1), (2,), network.distances([0, 1], [2]))
    removed_endpoint = panel.evaluate(network.distances(panel.origins, panel.destinations, [0]), (0,))
    assert removed_endpoint["od_count"] == 2
    assert removed_endpoint["od_reachable"] == .5
    assert removed_endpoint["efficiency_ratio"] == pytest.approx(2 / 3)
    assert removed_endpoint["lost_closed_endpoint_pairs"] == 1
    assert removed_endpoint["lost_surviving_endpoint_pairs"] == 0
    transit_cut = panel.evaluate(network.distances(panel.origins, panel.destinations, [1]), (1,))
    assert transit_cut["od_lost"] == 2
    assert transit_cut["lost_closed_endpoint_pairs"] == 1
    assert transit_cut["lost_surviving_endpoint_pairs"] == 1
    assert transit_cut["detour_median"] is None


def test_directions_and_original_component_denominator():
    graph = nx.MultiDiGraph()
    graph.add_edge(0, 1, length=5.0)
    network = RoadNetwork(graph)
    assert np.isinf(network.distances([1], [0])[0, 0])
    assert network.components()["scc_fraction"] == .5
    assert network.components([0])["wcc_fraction"] == .5
    assert network.components([0, 1])["wcc_fraction"] == 0


@pytest.mark.parametrize("weight", [0, -1, np.nan, np.inf])
def test_invalid_weights_rejected(weight):
    graph = line_graph()
    graph[0][1][0]["length"] = weight
    with pytest.raises(ValueError, match="invalid length"):
        RoadNetwork(graph)


def test_input_graph_mutation_cannot_change_network():
    graph = line_graph()
    network = RoadNetwork(graph)
    graph[0][1][0]["length"] = 10000
    graph.remove_node(1)
    assert network.distances([0], [2])[0, 0] == 20


def test_segment_ids_do_not_depend_on_edge_insertion_order():
    graph = line_graph()
    reordered = nx.MultiDiGraph()
    reordered.add_nodes_from(reversed(list(graph.nodes(data=True))))
    for u, v, key, attributes in reversed(list(graph.edges(keys=True, data=True))):
        reordered.add_edge(u, v, key=key, **attributes)
    assert RoadNetwork(graph).segments == RoadNetwork(reordered).segments


def test_distinct_geometries_are_not_closed_as_one_segment():
    from shapely.geometry import LineString
    graph = line_graph()
    graph.add_edge(0, 1, length=12, osmid=100, geometry=LineString([(0, 0), (.5, .5), (1, 0)]))
    groups = RoadNetwork(graph).segments
    assert len(groups) == 3
    assert next(item for item in groups if (0, 1, 1) in item.arcs).arcs == ((0, 1, 1),)


def test_small_multigraph_matches_networkx_for_multiple_closures():
    rng = np.random.default_rng(42)
    graph = nx.MultiDiGraph()
    graph.add_nodes_from(range(8))
    for _ in range(50):
        u, v = rng.choice(8, 2, replace=False).tolist()
        graph.add_edge(u, v, length=float(rng.integers(1, 100)))
    network = RoadNetwork(graph)
    for removed, closed in (((), ()), ((2,), ()), ((3, 5), ()), ((), tuple(list(graph.edges(keys=True))[:4]))):
        expected_graph = graph.copy()
        expected_graph.remove_edges_from(closed)
        expected_graph.remove_nodes_from(removed)
        actual = network.distances(network.nodes, network.nodes, removed, closed)
        for i, origin in enumerate(network.nodes):
            expected = nx.single_source_dijkstra_path_length(expected_graph, origin, weight="length") if (
                origin in expected_graph
            ) else {}
            for j, destination in enumerate(network.nodes):
                assert actual[i, j] == expected.get(destination, np.inf)


def test_concurrent_cuts_equal_sequential_results_and_preserve_baseline():
    network = RoadNetwork(line_graph())
    cuts = [(0,), (1,), (2,), ()]
    expected = [network.distances([0, 1], [1, 2], removed=cut) for cut in cuts]
    with ThreadPoolExecutor(max_workers=4) as executor:
        actual = list(executor.map(lambda cut: network.distances([0, 1], [1, 2], removed=cut), cuts))
    for left, right in zip(expected, actual):
        np.testing.assert_array_equal(left, right)
    assert network.distances([0], [2])[0, 0] == 20


def test_panel_owns_baseline_and_rejects_invalid_evaluation():
    baseline = np.array([[10.0]])
    panel = ODPanel((0,), (1,), baseline)
    baseline[0, 0] = 100
    assert panel.baseline[0, 0] == 10
    with pytest.raises(ValueError):
        panel.baseline[0, 0] = 20
    for invalid in (np.array([[0.0]]), np.array([[np.nan]]), np.array([[1.0, 2.0]])):
        with pytest.raises(ValueError):
            panel.evaluate(invalid)


def test_nested_damage_is_monotonic_and_unknown_targets_are_rejected():
    network = RoadNetwork(line_graph())
    panel = ODPanel.sample(network, n_origins=3, n_destinations=3)
    efficiency = [panel.evaluate(network.distances(panel.origins, panel.destinations, range(count)))[
        "efficiency_ratio"
    ] for count in range(4)]
    assert np.all(np.diff(efficiency) <= 1e-12)
    assert efficiency[-1] == 0
    with pytest.raises(ValueError, match="removed node"):
        network.matrix([999])
    with pytest.raises(ValueError, match="closed arc"):
        network.matrix(closed_arcs=[(0, 1, 99)])
