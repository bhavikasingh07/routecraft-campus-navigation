import pytest

from app.algorithms.dijkstra import NoPathError, build_adjacency_list, shortest_path


def test_simple_path():
    edges = [
        (1, 2, 5.0, True),
        (2, 3, 3.0, True),
        (1, 3, 10.0, True),
    ]
    graph = build_adjacency_list(edges)
    path, distance = shortest_path(graph, 1, 3)
    assert path == [1, 2, 3]
    assert distance == 8.0


def test_source_equals_target():
    graph = build_adjacency_list([(1, 2, 5.0, True)])
    path, distance = shortest_path(graph, 1, 1)
    assert path == [1]
    assert distance == 0.0


def test_no_path_between_disconnected_components():
    edges = [(1, 2, 5.0, True), (3, 4, 5.0, True)]
    graph = build_adjacency_list(edges)
    with pytest.raises(NoPathError):
        shortest_path(graph, 1, 4)


def test_unknown_node_raises():
    graph = build_adjacency_list([(1, 2, 5.0, True)])
    with pytest.raises(NoPathError):
        shortest_path(graph, 1, 99)


def test_directed_edge_is_not_traversable_backwards():
    edges = [(1, 2, 5.0, False)]
    graph = build_adjacency_list(edges)
    path, distance = shortest_path(graph, 1, 2)
    assert path == [1, 2]
    assert distance == 5.0
    with pytest.raises(NoPathError):
        shortest_path(graph, 2, 1)


def test_equal_weight_ties_still_find_shortest_total():
    # Two paths from 1 to 4, both length 10: via 2 (5+5) and via 3 (4+6).
    edges = [
        (1, 2, 5.0, True),
        (2, 4, 5.0, True),
        (1, 3, 4.0, True),
        (3, 4, 6.0, True),
    ]
    graph = build_adjacency_list(edges)
    path, distance = shortest_path(graph, 1, 4)
    assert distance == 10.0
    assert path[0] == 1 and path[-1] == 4
    assert path in ([1, 2, 4], [1, 3, 4])


def test_picks_shorter_path_over_longer_alternative():
    edges = [
        (1, 2, 1.0, True),
        (2, 3, 1.0, True),
        (3, 4, 1.0, True),
        (1, 4, 100.0, True),
    ]
    graph = build_adjacency_list(edges)
    path, distance = shortest_path(graph, 1, 4)
    assert path == [1, 2, 3, 4]
    assert distance == 3.0


def test_larger_synthetic_graph():
    # A 5x5 grid graph, each cell connected to its right and down neighbor
    # with weight 1. Node id = row * 5 + col. Shortest path corner-to-corner
    # is a Manhattan-distance staircase of length 8.
    edges = []
    size = 5
    for row in range(size):
        for col in range(size):
            node = row * size + col
            if col + 1 < size:
                edges.append((node, node + 1, 1.0, True))
            if row + 1 < size:
                edges.append((node, node + size, 1.0, True))

    graph = build_adjacency_list(edges)
    path, distance = shortest_path(graph, 0, size * size - 1)
    assert distance == 2 * (size - 1)
    assert path[0] == 0
    assert path[-1] == size * size - 1
    assert len(path) == distance + 1
