"""
Linked Lists — Singly and Doubly Linked.
Also includes LRU Cache (classic interview structure) built on a
doubly linked list + hash table for O(1) get and put.
"""

from __future__ import annotations
from typing import Any


# ── Singly Linked List ────────────────────────────────────────────────────────

class SLLNode:
    __slots__ = ("data", "next")
    def __init__(self, data, next_node=None):
        self.data = data
        self.next = next_node


class SinglyLinkedList:
    """
    Singly Linked List with O(1) head insert/delete and O(n) tail/search.
    """

    def __init__(self):
        self._head: SLLNode | None = None
        self._size = 0

    def prepend(self, data):
        self._head = SLLNode(data, self._head)
        self._size += 1

    def append(self, data):
        new_node = SLLNode(data)
        if not self._head:
            self._head = new_node
        else:
            cur = self._head
            while cur.next:
                cur = cur.next
            cur.next = new_node
        self._size += 1

    def delete(self, data) -> bool:
        if not self._head:
            return False
        if self._head.data == data:
            self._head = self._head.next
            self._size -= 1
            return True
        cur = self._head
        while cur.next:
            if cur.next.data == data:
                cur.next = cur.next.next
                self._size -= 1
                return True
            cur = cur.next
        return False

    def reverse(self):
        """Reverse in-place. O(n)."""
        prev, cur = None, self._head
        while cur:
            nxt = cur.next
            cur.next = prev
            prev = cur
            cur = nxt
        self._head = prev

    def to_list(self):
        result, cur = [], self._head
        while cur:
            result.append(cur.data)
            cur = cur.next
        return result

    def __len__(self):    return self._size
    def __repr__(self):   return " -> ".join(str(x) for x in self.to_list())


# ── Doubly Linked List ────────────────────────────────────────────────────────

class DLLNode:
    __slots__ = ("data", "prev", "next", "key")
    def __init__(self, key=None, data=None):
        self.key = key
        self.data = data
        self.prev: DLLNode | None = None
        self.next: DLLNode | None = None


class DoublyLinkedList:
    """
    Doubly Linked List with sentinel head/tail.
    O(1) insert at head/tail, O(1) remove of any node (given reference).
    """

    def __init__(self):
        self._head = DLLNode()   # sentinel
        self._tail = DLLNode()   # sentinel
        self._head.next = self._tail
        self._tail.prev = self._head
        self._size = 0

    def insert_after(self, node: DLLNode, new_node: DLLNode):
        new_node.prev = node
        new_node.next = node.next
        node.next.prev = new_node
        node.next = new_node
        self._size += 1

    def remove(self, node: DLLNode):
        node.prev.next = node.next
        node.next.prev = node.prev
        self._size -= 1

    def prepend(self, key, data) -> DLLNode:
        node = DLLNode(key, data)
        self.insert_after(self._head, node)
        return node

    def append(self, key, data) -> DLLNode:
        node = DLLNode(key, data)
        self.insert_after(self._tail.prev, node)
        return node

    def pop_tail(self) -> DLLNode | None:
        """Remove and return last real node."""
        if self._tail.prev is self._head:
            return None
        node = self._tail.prev
        self.remove(node)
        return node

    def __len__(self):  return self._size


# ── LRU Cache ─────────────────────────────────────────────────────────────────

class LRUCache:
    """
    Least-Recently-Used Cache.
    O(1) get and put using a hash table + doubly linked list.

    Intuition: The DLL keeps order of recency; the hash table gives
    O(1) access to any node. On access, a node is moved to the front.
    On capacity overflow, the tail (least recent) is evicted.
    """

    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self._capacity = capacity
        self._map: dict[Any, DLLNode] = {}
        self._dll = DoublyLinkedList()

    def get(self, key) -> Any:
        """Return value for key, or -1. O(1)."""
        if key not in self._map:
            return -1
        node = self._map[key]
        # Move to front (most recently used)
        self._dll.remove(node)
        self._dll.insert_after(self._dll._head, node)
        return node.data

    def put(self, key, value):
        """Insert or update key. Evicts LRU if at capacity. O(1)."""
        if key in self._map:
            node = self._map[key]
            node.data = value
            self._dll.remove(node)
            self._dll.insert_after(self._dll._head, node)
        else:
            if len(self._map) >= self._capacity:
                evicted = self._dll.pop_tail()
                if evicted:
                    del self._map[evicted.key]
            node = self._dll.prepend(key, value)
            self._map[key] = node

    def __len__(self):
        return len(self._map)

    def __repr__(self):
        items = []
        cur = self._dll._head.next
        while cur is not self._dll._tail:
            items.append(f"{cur.key}:{cur.data}")
            cur = cur.next
        return f"LRUCache([{', '.join(items)}], capacity={self._capacity})"
