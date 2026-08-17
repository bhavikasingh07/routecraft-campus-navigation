"""Dijkstra's shortest-path algorithm over the campus walkway graph.

Nodes are building entrances or path junctions (app.models.graph.GraphNode);
edges are walkable segments with a real distance in meters. Implemented from
scratch with a binary heap (Python's heapq) — no shortest-path library calls.

Time complexity: O((V + E) log V), using a binary min-heap where each edge
relaxation triggers at most one heap push. Space complexity: O(V + E) for
the adjacency list plus O(V) for the distance/visited tracking.
"""

import heapq
from dataclasses import dataclass


@dataclass(frozen=True)
class Edge:
    to: int
    weight: float


AdjacencyList = dict[int, list[Edge]]


class NoPathError(Exception):
    """Raised when no path exists between the requested source and target nodes."""


def build_adjacency_list(
    edges: list[tuple[int, int, float, bool]],
) -> AdjacencyList:
    """Builds an adjacency list from (from_id, to_id, weight, bidirectional) tuples."""
    graph: AdjacencyList = {}
    for from_id, to_id, weight, bidirectional in edges:
        graph.setdefault(from_id, []).append(Edge(to=to_id, weight=weight))
        if bidirectional:
            graph.setdefault(to_id, []).append(Edge(to=from_id, weight=weight))
        else:
            graph.setdefault(to_id, [])
    return graph


def shortest_path(
    graph: AdjacencyList, source: int, target: int
) -> tuple[list[int], float]:
    """Returns (path_as_node_ids, total_distance) for the shortest path from
    source to target. Raises NoPathError if source/target are unknown or
    unreachable from each other.

    Ties (multiple paths with equal total weight) resolve to whichever path
    the heap pops first — deterministic for a given graph and heap ordering,
    but not guaranteed to prefer any particular tie-break rule.
    """
    if source not in graph or target not in graph:
        raise NoPathError(f"Unknown node: {source if source not in graph else target}")

    if source == target:
        return [source], 0.0

    distances: dict[int, float] = {source: 0.0}
    previous: dict[int, int] = {}
    visited: set[int] = set()
    heap: list[tuple[float, int]] = [(0.0, source)]

    while heap:
        dist, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)

        if node == target:
            break

        for edge in graph.get(node, []):
            if edge.to in visited:
                continue
            new_dist = dist + edge.weight
            if new_dist < distances.get(edge.to, float("inf")):
                distances[edge.to] = new_dist
                previous[edge.to] = node
                heapq.heappush(heap, (new_dist, edge.to))

    if target not in distances:
        raise NoPathError(f"No path exists between {source} and {target}")

    path = [target]
    while path[-1] != source:
        path.append(previous[path[-1]])
    path.reverse()

    return path, distances[target]
