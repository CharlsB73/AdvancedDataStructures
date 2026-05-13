"""
Graph — Adjacency List Representation
Supports directed / undirected, weighted / unweighted graphs.

Included algorithms:
  - BFS  (shortest path in unweighted graph)
  - DFS  (cycle detection, topological sort, connected components)
  - Dijkstra (shortest path in weighted graph, non-negative weights)
  - Bellman-Ford (shortest path, handles negative weights)
  - Kruskal (MST via Union-Find)
  - Prim (MST via min-heap)
  - Topological Sort (Kahn's algorithm)
"""

from __future__ import annotations
from collections import defaultdict, deque
import heapq
from typing import Any, Generator


class Graph:
    """
    Weighted, directed graph by default.
    Set directed=False for an undirected graph.
    """

    def __init__(self, directed: bool = True):
        self.directed = directed
        self._adj: dict[Any, list[tuple[Any, float]]] = defaultdict(list)
        self._vertices: set = set()

    # ── construction ─────────────────────────────────────────────────────────

    def add_vertex(self, v):
        self._vertices.add(v)

    def add_edge(self, u, v, weight: float = 1.0):
        self._vertices.update([u, v])
        self._adj[u].append((v, weight))
        if not self.directed:
            self._adj[v].append((u, weight))

    @property
    def vertices(self):
        return set(self._vertices)

    @property
    def edges(self):
        result = []
        for u, neighbors in self._adj.items():
            for v, w in neighbors:
                result.append((u, v, w))
        return result

    # ── BFS ──────────────────────────────────────────────────────────────────

    def bfs(self, start) -> list:
        """Breadth-First traversal. O(V + E)."""
        visited = {start}
        queue = deque([start])
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor, _ in self._adj[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def shortest_path_bfs(self, start, end) -> list | None:
        """
        Shortest path (fewest edges) via BFS. O(V + E).
        Returns list of nodes or None if unreachable.
        """
        if start == end:
            return [start]
        visited = {start}
        queue = deque([(start, [start])])
        while queue:
            node, path = queue.popleft()
            for neighbor, _ in self._adj[node]:
                if neighbor == end:
                    return path + [neighbor]
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        return None

    # ── DFS ──────────────────────────────────────────────────────────────────

    def dfs(self, start) -> list:
        """Depth-First traversal (iterative). O(V + E)."""
        visited = set()
        stack = [start]
        order = []
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            order.append(node)
            for neighbor, _ in reversed(self._adj[node]):
                if neighbor not in visited:
                    stack.append(neighbor)
        return order

    def has_cycle(self) -> bool:
        """Detect a cycle using DFS coloring. O(V + E)."""
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {v: WHITE for v in self._vertices}

        def dfs_visit(u) -> bool:
            color[u] = GRAY
            for v, _ in self._adj[u]:
                if color[v] == GRAY:
                    return True
                if color[v] == WHITE and dfs_visit(v):
                    return True
            color[u] = BLACK
            return False

        return any(dfs_visit(v) for v in self._vertices if color[v] == WHITE)

    def connected_components(self) -> list[set]:
        """Find all connected components (for undirected graphs). O(V + E)."""
        visited = set()
        components = []

        def explore(v, component):
            visited.add(v)
            component.add(v)
            for neighbor, _ in self._adj[v]:
                if neighbor not in visited:
                    explore(neighbor, component)

        for v in self._vertices:
            if v not in visited:
                comp = set()
                explore(v, comp)
                components.append(comp)
        return components

    # ── Dijkstra ─────────────────────────────────────────────────────────────

    def dijkstra(self, start) -> tuple[dict, dict]:
        """
        Single-source shortest paths. O((V + E) log V).
        Requires non-negative weights.
        Returns: (distances, predecessors)
        """
        dist = {v: float("inf") for v in self._vertices}
        prev = {v: None for v in self._vertices}
        dist[start] = 0
        heap = [(0, start)]

        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in self._adj[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    prev[v] = u
                    heapq.heappush(heap, (dist[v], v))

        return dist, prev

    def shortest_path_dijkstra(self, start, end) -> tuple[list | None, float]:
        """Return (path, cost) from start to end using Dijkstra."""
        dist, prev = self.dijkstra(start)
        if dist[end] == float("inf"):
            return None, float("inf")
        path, node = [], end
        while node is not None:
            path.append(node)
            node = prev[node]
        return path[::-1], dist[end]

    # ── Bellman-Ford ─────────────────────────────────────────────────────────

    def bellman_ford(self, start) -> tuple[dict, dict] | None:
        """
        Single-source shortest paths with negative weights. O(V * E).
        Returns None if a negative cycle is detected.
        """
        dist = {v: float("inf") for v in self._vertices}
        prev = {v: None for v in self._vertices}
        dist[start] = 0

        for _ in range(len(self._vertices) - 1):
            for u, v, w in self.edges:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    prev[v] = u

        # Check for negative cycles
        for u, v, w in self.edges:
            if dist[u] + w < dist[v]:
                return None   # negative cycle detected

        return dist, prev

    # ── Kruskal (MST) ─────────────────────────────────────────────────────────

    def kruskal_mst(self) -> list[tuple]:
        """
        Minimum Spanning Tree via Kruskal's algorithm. O(E log E).
        Uses Union-Find (disjoint sets) to detect cycles.
        """
        parent = {v: v for v in self._vertices}
        rank = {v: 0 for v in self._vertices}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]   # path compression
                x = parent[x]
            return x

        def union(x, y) -> bool:
            px, py = find(x), find(y)
            if px == py:
                return False
            if rank[px] < rank[py]:
                px, py = py, px
            parent[py] = px
            if rank[px] == rank[py]:
                rank[px] += 1
            return True

        mst = []
        for u, v, w in sorted(self.edges, key=lambda e: e[2]):
            if union(u, v):
                mst.append((u, v, w))
                if len(mst) == len(self._vertices) - 1:
                    break
        return mst

    # ── Prim (MST) ───────────────────────────────────────────────────────────

    def prim_mst(self, start=None) -> list[tuple]:
        """
        Minimum Spanning Tree via Prim's algorithm. O((V + E) log V).
        """
        if not self._vertices:
            return []
        start = start or next(iter(self._vertices))
        in_mst = set()
        mst = []
        heap = [(0, start, None)]   # (weight, to, from)

        while heap and len(in_mst) < len(self._vertices):
            w, u, prev = heapq.heappop(heap)
            if u in in_mst:
                continue
            in_mst.add(u)
            if prev is not None:
                mst.append((prev, u, w))
            for v, edge_w in self._adj[u]:
                if v not in in_mst:
                    heapq.heappush(heap, (edge_w, v, u))
        return mst

    # ── Topological Sort ─────────────────────────────────────────────────────

    def topological_sort(self) -> list | None:
        """
        Kahn's algorithm (BFS-based). O(V + E).
        Returns sorted list, or None if graph has a cycle.
        """
        in_degree = {v: 0 for v in self._vertices}
        for u, v, _ in self.edges:
            in_degree[v] += 1

        queue = deque(v for v in self._vertices if in_degree[v] == 0)
        order = []

        while queue:
            u = queue.popleft()
            order.append(u)
            for v, _ in self._adj[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)

        return order if len(order) == len(self._vertices) else None

    # ── misc ─────────────────────────────────────────────────────────────────

    def __repr__(self):
        return (f"Graph(vertices={len(self._vertices)}, "
                f"edges={len(self.edges)}, directed={self.directed})")
