"""
Hash Table — Two implementations:
  1. ChainingHashTable  — separate chaining with linked lists (simple, robust)
  2. OpenAddressingHashTable — linear probing (cache-friendly, no extra nodes)

Both support O(1) average insert / search / delete.
"""

from __future__ import annotations


# ── Chaining ──────────────────────────────────────────────────────────────────

class _ChainNode:
    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, next_node=None):
        self.key = key
        self.value = value
        self.next = next_node


class ChainingHashTable:
    """
    Hash table using separate chaining.
    Load factor α = n/m is kept below MAX_LOAD_FACTOR via dynamic resizing.
    Expected O(1) per operation when α is bounded.
    """

    MAX_LOAD_FACTOR = 0.75
    INITIAL_CAPACITY = 16

    def __init__(self, capacity: int = INITIAL_CAPACITY):
        self._capacity = capacity
        self._size = 0
        self._buckets: list[_ChainNode | None] = [None] * self._capacity

    def _hash(self, key) -> int:
        return hash(key) % self._capacity

    def set(self, key, value):
        """Insert or update key-value pair. Amortized O(1)."""
        if self._size / self._capacity >= self.MAX_LOAD_FACTOR:
            self._resize()
        idx = self._hash(key)
        node = self._buckets[idx]
        while node:
            if node.key == key:
                node.value = value
                return
            node = node.next
        # Prepend new node (O(1))
        self._buckets[idx] = _ChainNode(key, value, self._buckets[idx])
        self._size += 1

    def get(self, key, default=None):
        """Return value for key, or default. Average O(1)."""
        idx = self._hash(key)
        node = self._buckets[idx]
        while node:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def delete(self, key) -> bool:
        """Remove key. Returns True if found. Average O(1)."""
        idx = self._hash(key)
        prev, node = None, self._buckets[idx]
        while node:
            if node.key == key:
                if prev:
                    prev.next = node.next
                else:
                    self._buckets[idx] = node.next
                self._size -= 1
                return True
            prev, node = node, node.next
        return False

    def _resize(self):
        """Double capacity and rehash all entries. Amortized O(n)."""
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [None] * self._capacity
        self._size = 0
        for head in old_buckets:
            node = head
            while node:
                self.set(node.key, node.value)
                node = node.next

    def items(self):
        for head in self._buckets:
            node = head
            while node:
                yield node.key, node.value
                node = node.next

    def __contains__(self, key):   return self.get(key) is not None
    def __getitem__(self, key):    return self.get(key)
    def __setitem__(self, key, v): self.set(key, v)
    def __delitem__(self, key):    self.delete(key)
    def __len__(self):             return self._size
    def __repr__(self):
        return f"ChainingHashTable(size={self._size}, capacity={self._capacity})"


# ── Open Addressing (Linear Probing) ──────────────────────────────────────────

_DELETED = object()   # sentinel for tombstone slots


class OpenAddressingHashTable:
    """
    Hash table using open addressing with linear probing.
    Probing: h(k, i) = (hash(k) + i) mod m
    Load factor is kept < 0.5 to avoid clustering.
    """

    MAX_LOAD_FACTOR = 0.5
    INITIAL_CAPACITY = 16

    def __init__(self, capacity: int = INITIAL_CAPACITY):
        self._capacity = capacity
        self._size = 0
        self._keys   = [None] * capacity
        self._values = [None] * capacity

    def _probe(self, key):
        """Linear probe: yields indices until an empty or matching slot."""
        start = hash(key) % self._capacity
        for i in range(self._capacity):
            yield (start + i) % self._capacity

    def set(self, key, value):
        if (self._size + 1) / self._capacity >= self.MAX_LOAD_FACTOR:
            self._resize()
        first_deleted = None
        for idx in self._probe(key):
            if self._keys[idx] is None:
                slot = first_deleted if first_deleted is not None else idx
                self._keys[slot] = key
                self._values[slot] = value
                self._size += 1
                return
            if self._keys[idx] is _DELETED:
                if first_deleted is None:
                    first_deleted = idx
            elif self._keys[idx] == key:
                self._values[idx] = value
                return

    def get(self, key, default=None):
        for idx in self._probe(key):
            if self._keys[idx] is None:
                return default
            if self._keys[idx] != _DELETED and self._keys[idx] == key:
                return self._values[idx]
        return default

    def delete(self, key) -> bool:
        for idx in self._probe(key):
            if self._keys[idx] is None:
                return False
            if self._keys[idx] != _DELETED and self._keys[idx] == key:
                self._keys[idx] = _DELETED   # tombstone
                self._values[idx] = None
                self._size -= 1
                return True
        return False

    def _resize(self):
        old_keys, old_vals = self._keys, self._values
        self._capacity *= 2
        self._keys   = [None] * self._capacity
        self._values = [None] * self._capacity
        self._size = 0
        for k, v in zip(old_keys, old_vals):
            if k is not None and k is not _DELETED:
                self.set(k, v)

    def items(self):
        for k, v in zip(self._keys, self._values):
            if k is not None and k is not _DELETED:
                yield k, v

    def __contains__(self, key):   return self.get(key) is not None
    def __getitem__(self, key):    return self.get(key)
    def __setitem__(self, key, v): self.set(key, v)
    def __delitem__(self, key):    self.delete(key)
    def __len__(self):             return self._size
    def __repr__(self):
        return f"OpenAddressingHashTable(size={self._size}, capacity={self._capacity})"
