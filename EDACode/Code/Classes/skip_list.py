"""
Skip List — Probabilistic Data Structure
Expected O(log n) search, insert, and delete.
Intuition: multiple sorted linked lists layered on top of each other,
each acting as an "express lane" — like a subway vs local train network.
"""

import math
import random


class _SkipNode:
    __slots__ = ("key", "value", "forward")

    def __init__(self, key, value, level: int):
        self.key = key
        self.value = value
        self.forward: list[_SkipNode | None] = [None] * (level + 1)


class SkipList:
    """
    Skip List with configurable max levels and promotion probability.
    Default probability p=0.5 gives O(log n) expected height.
    """

    def __init__(self, max_levels: int = 16, p: float = 0.5):
        self._max_levels = max_levels
        self._p = p
        self._level = 0    # current highest level in use
        self._size = 0
        # Sentinel head node with -inf key
        self._head = _SkipNode(float("-inf"), None, max_levels)

    # ── level generation ──────────────────────────────────────────────────

    def _random_level(self) -> int:
        """
        Geometric distribution: level k is chosen with probability p^k(1-p).
        Expected level = 1/(1-p) ≈ log_{1/p}(n).
        """
        level = 0
        while random.random() < self._p and level < self._max_levels:
            level += 1
        return level

    # ── core operations ───────────────────────────────────────────────────

    def insert(self, key, value=None):
        """Insert or update key. Expected O(log n)."""
        update = [None] * (self._max_levels + 1)
        current = self._head

        # Walk down from the top level, recording predecessors
        for i in range(self._level, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
            update[i] = current

        # Check for existing key
        next_node = current.forward[0]
        if next_node and next_node.key == key:
            next_node.value = value
            return

        new_level = self._random_level()
        if new_level > self._level:
            for i in range(self._level + 1, new_level + 1):
                update[i] = self._head
            self._level = new_level

        new_node = _SkipNode(key, value, new_level)
        for i in range(new_level + 1):
            new_node.forward[i] = update[i].forward[i]
            update[i].forward[i] = new_node

        self._size += 1

    def search(self, key):
        """Return value for key, or None. Expected O(log n)."""
        current = self._head
        for i in range(self._level, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
        node = current.forward[0]
        if node and node.key == key:
            return node.value
        return None

    def delete(self, key) -> bool:
        """Remove key. Expected O(log n)."""
        update = [None] * (self._max_levels + 1)
        current = self._head

        for i in range(self._level, -1, -1):
            while current.forward[i] and current.forward[i].key < key:
                current = current.forward[i]
            update[i] = current

        target = current.forward[0]
        if not target or target.key != key:
            return False

        for i in range(self._level + 1):
            if update[i].forward[i] != target:
                break
            update[i].forward[i] = target.forward[i]

        while self._level > 0 and not self._head.forward[self._level]:
            self._level -= 1

        self._size -= 1
        return True

    def range_query(self, lo, hi):
        """Return all (key, value) pairs with lo <= key <= hi. O(log n + k)."""
        result = []
        current = self._head
        for i in range(self._level, -1, -1):
            while current.forward[i] and current.forward[i].key < lo:
                current = current.forward[i]
        node = current.forward[0]
        while node and node.key <= hi:
            result.append((node.key, node.value))
            node = node.forward[0]
        return result

    def to_list(self):
        """Return all (key, value) pairs in sorted order."""
        result = []
        node = self._head.forward[0]
        while node:
            result.append((node.key, node.value))
            node = node.forward[0]
        return result

    def __contains__(self, key):  return self.search(key) is not None
    def __len__(self):            return self._size
    def __repr__(self):
        return (f"SkipList(size={self._size}, "
                f"levels={self._level}, max_levels={self._max_levels})")
