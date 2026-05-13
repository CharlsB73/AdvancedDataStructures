"""
Tests for AVL Tree
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
import random
from Classes.avl_tree import AVLTree


class TestAVLTree(unittest.TestCase):

    def setUp(self):
        self.tree = AVLTree()

    # ── basic operations ─────────────────────────────────────────────────

    def test_insert_and_search(self):
        self.tree.insert(5)
        self.tree.insert(3)
        self.tree.insert(7)
        self.assertIn(5, self.tree)
        self.assertIn(3, self.tree)
        self.assertIn(7, self.tree)
        self.assertNotIn(99, self.tree)

    def test_insert_with_value(self):
        self.tree.insert("key1", "value1")
        self.assertEqual(self.tree.search("key1"), "value1")

    def test_update_existing_key(self):
        self.tree.insert(1, "old")
        self.tree.insert(1, "new")
        self.assertEqual(self.tree.search(1), "new")
        self.assertEqual(len(self.tree), 1)

    def test_delete(self):
        for v in [5, 3, 7, 1, 4]:
            self.tree.insert(v)
        self.tree.delete(3)
        self.assertNotIn(3, self.tree)
        self.assertEqual(len(self.tree), 4)

    def test_delete_nonexistent(self):
        self.tree.insert(5)
        self.tree.delete(999)    # should not raise
        self.assertEqual(len(self.tree), 1)

    # ── BST ordering ─────────────────────────────────────────────────────

    def test_inorder_sorted(self):
        keys = [5, 3, 7, 1, 9, 2, 8]
        for k in keys:
            self.tree.insert(k)
        result = [k for k, _ in self.tree.inorder()]
        self.assertEqual(result, sorted(keys))

    # ── balance invariant ────────────────────────────────────────────────

    def test_height_after_right_heavy_inserts(self):
        """Inserting 1,2,3,... without AVL would give O(n) height; with it ~log2(n)."""
        n = 100
        for i in range(1, n + 1):
            self.tree.insert(i)
        height = self.tree._root.height
        import math
        self.assertLessEqual(height, 2 * math.log2(n + 2))

    def test_balance_factor_all_nodes(self):
        """Every node must have |balance_factor| <= 1."""
        keys = random.sample(range(1000), 200)
        for k in keys:
            self.tree.insert(k)
        self._check_balance(self.tree._root)

    def _check_balance(self, node):
        if node is None:
            return
        bf = self.tree._balance_factor(node)
        self.assertIn(bf, [-1, 0, 1], f"Balance factor {bf} at node {node.key}")
        self._check_balance(node.left)
        self._check_balance(node.right)

    # ── size tracking ────────────────────────────────────────────────────

    def test_size_after_operations(self):
        for i in range(10):
            self.tree.insert(i)
        self.assertEqual(len(self.tree), 10)
        self.tree.delete(5)
        self.assertEqual(len(self.tree), 9)
        self.tree.insert(5)
        self.assertEqual(len(self.tree), 10)

    # ── edge cases ───────────────────────────────────────────────────────

    def test_empty_tree(self):
        self.assertEqual(len(self.tree), 0)
        self.assertIsNone(self.tree.search(1))
        self.assertEqual(self.tree.inorder(), [])

    def test_single_element(self):
        self.tree.insert(42)
        self.assertIn(42, self.tree)
        self.tree.delete(42)
        self.assertEqual(len(self.tree), 0)

    def test_large_random_insert_delete(self):
        keys = random.sample(range(10000), 500)
        for k in keys:
            self.tree.insert(k)
        # Delete half randomly
        to_delete = random.sample(keys, 250)
        for k in to_delete:
            self.tree.delete(k)
        self.assertEqual(len(self.tree), 250)
        # Remaining keys should still be in tree
        remaining = set(keys) - set(to_delete)
        for k in remaining:
            self.assertIn(k, self.tree)


if __name__ == "__main__":
    unittest.main(verbosity=2)
