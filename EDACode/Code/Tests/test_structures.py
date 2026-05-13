"""
Tests for Hash Tables, Skip List, Graph (with algorithms), and Trie
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
import random
from Classes.hash_table import ChainingHashTable, OpenAddressingHashTable
from Classes.skip_list import SkipList
from Classes.graph import Graph
from Classes.trie import Trie


# ── Hash Tables ───────────────────────────────────────────────────────────────

class HashTableTestMixin:
    """Shared tests for both hash table implementations."""

    def make_table(self):
        raise NotImplementedError

    def test_set_and_get(self):
        t = self.make_table()
        t.set("name", "Alice")
        self.assertEqual(t.get("name"), "Alice")

    def test_update_existing_key(self):
        t = self.make_table()
        t["x"] = 1
        t["x"] = 2
        self.assertEqual(t["x"], 2)
        self.assertEqual(len(t), 1)

    def test_delete(self):
        t = self.make_table()
        t["k"] = "v"
        self.assertTrue(t.delete("k"))
        self.assertNotIn("k", t)

    def test_delete_nonexistent(self):
        t = self.make_table()
        self.assertFalse(t.delete("ghost"))

    def test_default_value(self):
        t = self.make_table()
        self.assertIsNone(t.get("missing"))
        self.assertEqual(t.get("missing", 42), 42)

    def test_resize_and_correctness(self):
        t = self.make_table()
        n = 200
        for i in range(n):
            t[f"key{i}"] = i
        self.assertEqual(len(t), n)
        for i in range(n):
            self.assertEqual(t[f"key{i}"], i)

    def test_integer_keys(self):
        t = self.make_table()
        for i in range(50):
            t[i] = i * 2
        for i in range(50):
            self.assertEqual(t[i], i * 2)

    def test_items(self):
        t = self.make_table()
        d = {"a": 1, "b": 2, "c": 3}
        for k, v in d.items():
            t[k] = v
        self.assertEqual(dict(t.items()), d)


class TestChainingHashTable(HashTableTestMixin, unittest.TestCase):
    def make_table(self):
        return ChainingHashTable()


class TestOpenAddressingHashTable(HashTableTestMixin, unittest.TestCase):
    def make_table(self):
        return OpenAddressingHashTable()


# ── Skip List ─────────────────────────────────────────────────────────────────

class TestSkipList(unittest.TestCase):

    def test_insert_and_search(self):
        sl = SkipList()
        sl.insert(3, "three")
        sl.insert(1, "one")
        sl.insert(5, "five")
        self.assertEqual(sl.search(3), "three")
        self.assertIsNone(sl.search(99))

    def test_sorted_order(self):
        sl = SkipList()
        keys = random.sample(range(100), 20)
        for k in keys:
            sl.insert(k)
        result = [k for k, _ in sl.to_list()]
        self.assertEqual(result, sorted(keys))

    def test_delete(self):
        sl = SkipList()
        for k in [1, 2, 3, 4, 5]:
            sl.insert(k)
        self.assertTrue(sl.delete(3))
        self.assertNotIn(3, sl)
        self.assertEqual(len(sl), 4)

    def test_delete_nonexistent(self):
        sl = SkipList()
        self.assertFalse(sl.delete(999))

    def test_range_query(self):
        sl = SkipList()
        for k in range(1, 11):
            sl.insert(k, k * 10)
        result = [k for k, _ in sl.range_query(3, 7)]
        self.assertEqual(result, [3, 4, 5, 6, 7])

    def test_large(self):
        sl = SkipList()
        keys = random.sample(range(10000), 500)
        for k in keys:
            sl.insert(k)
        result = [k for k, _ in sl.to_list()]
        self.assertEqual(result, sorted(keys))


# ── Graph ─────────────────────────────────────────────────────────────────────

class TestGraph(unittest.TestCase):

    def _sample_graph(self):
        g = Graph(directed=False)
        edges = [(0,1,4),(0,2,1),(1,3,1),(2,3,5),(2,4,2),(3,5,3),(4,5,1)]
        for u, v, w in edges:
            g.add_edge(u, v, w)
        return g

    def test_bfs_visits_all(self):
        g = self._sample_graph()
        visited = g.bfs(0)
        self.assertEqual(set(visited), {0, 1, 2, 3, 4, 5})

    def test_bfs_shortest_path(self):
        g = self._sample_graph()
        path = g.shortest_path_bfs(0, 5)
        self.assertIsNotNone(path)
        self.assertEqual(path[0], 0)
        self.assertEqual(path[-1], 5)

    def test_dijkstra_distances(self):
        g = self._sample_graph()
        dist, _ = g.dijkstra(0)
        # Path 0->2->4->5 = 1+2+1 = 4
        self.assertEqual(dist[5], 4)

    def test_dijkstra_path(self):
        g = self._sample_graph()
        path, cost = g.shortest_path_dijkstra(0, 5)
        self.assertEqual(cost, 4)
        self.assertEqual(path[0], 0)
        self.assertEqual(path[-1], 5)

    def test_kruskal_mst_weight(self):
        g = self._sample_graph()
        mst = g.kruskal_mst()
        total = sum(w for _, _, w in mst)
        self.assertEqual(len(mst), 5)   # V-1 edges
        self.assertEqual(total, 8)      # 0-2(1)+2-4(2)+4-5(1)+1-3(1)+3-5(3) = 8
        # Just verify it's a spanning tree
        vertices = set()
        for u, v, _ in mst:
            vertices.update([u, v])
        self.assertEqual(len(vertices), 6)

    def test_cycle_detection_directed(self):
        g = Graph(directed=True)
        g.add_edge(0, 1)
        g.add_edge(1, 2)
        self.assertFalse(g.has_cycle())
        g.add_edge(2, 0)   # creates cycle
        self.assertTrue(g.has_cycle())

    def test_topological_sort(self):
        g = Graph(directed=True)
        g.add_edge("A", "B")
        g.add_edge("A", "C")
        g.add_edge("B", "D")
        g.add_edge("C", "D")
        order = g.topological_sort()
        self.assertIsNotNone(order)
        idx = {v: i for i, v in enumerate(order)}
        self.assertLess(idx["A"], idx["B"])
        self.assertLess(idx["A"], idx["C"])
        self.assertLess(idx["B"], idx["D"])

    def test_topological_sort_with_cycle_returns_none(self):
        g = Graph(directed=True)
        g.add_edge(0, 1)
        g.add_edge(1, 0)
        self.assertIsNone(g.topological_sort())

    def test_connected_components(self):
        g = Graph(directed=False)
        g.add_edge(0, 1)
        g.add_edge(2, 3)   # disconnected component
        comps = g.connected_components()
        self.assertEqual(len(comps), 2)

    def test_bellman_ford(self):
        g = Graph(directed=True)
        g.add_edge("s", "a", 10)
        g.add_edge("s", "b", 5)
        g.add_edge("a", "c", 1)
        g.add_edge("b", "a", 3)
        g.add_edge("b", "c", 9)
        dist, _ = g.bellman_ford("s")
        self.assertEqual(dist["c"], 9)   # s->b(5)->a(3)->c(1) = 9


# ── Trie ─────────────────────────────────────────────────────────────────────

class TestTrie(unittest.TestCase):

    def test_insert_and_search(self):
        t = Trie()
        t.insert("hello")
        t.insert("world")
        self.assertIn("hello", t)
        self.assertNotIn("hell", t)

    def test_starts_with(self):
        t = Trie()
        t.insert("python")
        self.assertTrue(t.starts_with("py"))
        self.assertFalse(t.starts_with("java"))

    def test_delete(self):
        t = Trie()
        t.insert("cat")
        t.insert("car")
        t.delete("cat")
        self.assertNotIn("cat", t)
        self.assertIn("car", t)

    def test_autocomplete(self):
        t = Trie()
        for w in ["apple", "app", "application", "apt", "banana"]:
            t.insert(w)
        suggestions = t.autocomplete("app")
        self.assertIn("app", suggestions)
        self.assertIn("apple", suggestions)
        self.assertNotIn("banana", suggestions)

    def test_count_words_with_prefix(self):
        t = Trie()
        for w in ["pre", "prefix", "prefer", "present", "other"]:
            t.insert(w)
        self.assertEqual(t.count_words_with_prefix("pre"), 4)
        self.assertEqual(t.count_words_with_prefix("pref"), 2)

    def test_empty_trie(self):
        t = Trie()
        self.assertFalse(t.search("anything"))
        self.assertEqual(t.autocomplete("any"), [])

    def test_size_tracking(self):
        t = Trie()
        words = ["a", "ab", "abc", "abcd"]
        for w in words:
            t.insert(w)
        self.assertEqual(len(t), 4)
        t.delete("ab")
        self.assertEqual(len(t), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
