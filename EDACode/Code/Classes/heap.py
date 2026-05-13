"""
Binary Heap — MinHeap and MaxHeap
Supports O(log n) insert/extract and O(1) peek.
Used as foundation for Priority Queues.
"""


class MinHeap:
    """
    Min-Heap: the smallest element is always at the root.
    Backed by a list; for node at index i:
        left child  → 2i + 1
        right child → 2i + 2
        parent      → (i - 1) // 2
    """

    def __init__(self):
        self._data = []

    # ── index helpers ────────────────────────────────────────────────────────

    @staticmethod
    def _parent(i):   return (i - 1) // 2
    @staticmethod
    def _left(i):     return 2 * i + 1
    @staticmethod
    def _right(i):    return 2 * i + 2

    def _swap(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    # ── core operations ──────────────────────────────────────────────────────

    def push(self, value):
        """Insert value. O(log n)."""
        self._data.append(value)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        """Remove and return minimum. O(log n)."""
        if not self._data:
            raise IndexError("pop from empty heap")
        self._swap(0, len(self._data) - 1)
        minimum = self._data.pop()
        if self._data:
            self._sift_down(0)
        return minimum

    def peek(self):
        """Return minimum without removing. O(1)."""
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0]

    def _sift_up(self, i):
        """Bubble element up until heap property is restored."""
        while i > 0:
            p = self._parent(i)
            if self._data[i] < self._data[p]:
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, i):
        """Sink element down until heap property is restored."""
        n = len(self._data)
        while True:
            smallest = i
            l, r = self._left(i), self._right(i)
            if l < n and self._data[l] < self._data[smallest]:
                smallest = l
            if r < n and self._data[r] < self._data[smallest]:
                smallest = r
            if smallest == i:
                break
            self._swap(i, smallest)
            i = smallest

    # ── bulk operations ──────────────────────────────────────────────────────

    @classmethod
    def heapify(cls, iterable):
        """Build heap from iterable in O(n) via Floyd's algorithm."""
        h = cls()
        h._data = list(iterable)
        # Start from last non-leaf and sift down
        for i in range(len(h._data) // 2 - 1, -1, -1):
            h._sift_down(i)
        return h

    def heapsort(self):
        """Return sorted list (ascending). Non-destructive. O(n log n)."""
        import copy
        tmp = copy.deepcopy(self)
        return [tmp.pop() for _ in range(len(tmp))]

    def __len__(self):       return len(self._data)
    def __bool__(self):      return bool(self._data)
    def __repr__(self):      return f"MinHeap({self._data})"


class MaxHeap(MinHeap):
    """
    Max-Heap: largest element at the root.
    Achieved by negating comparisons — internally stores values as-is
    but flips the comparison logic.
    """

    def _sift_up(self, i):
        while i > 0:
            p = self._parent(i)
            if self._data[i] > self._data[p]:   # flipped
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, i):
        n = len(self._data)
        while True:
            largest = i
            l, r = self._left(i), self._right(i)
            if l < n and self._data[l] > self._data[largest]:   # flipped
                largest = l
            if r < n and self._data[r] > self._data[largest]:   # flipped
                largest = r
            if largest == i:
                break
            self._swap(i, largest)
            i = largest

    def heapsort(self):
        """Return sorted list (descending)."""
        import copy
        tmp = copy.deepcopy(self)
        return [tmp.pop() for _ in range(len(tmp))]

    def __repr__(self):
        return f"MaxHeap({self._data})"


class PriorityQueue:
    """
    Min-priority queue with (priority, item) pairs.
    Lower priority number = higher urgency (like a hospital triage).
    """

    def __init__(self):
        self._heap = MinHeap()

    # NEW
    def __init__(self):
        self._heap = MinHeap()
        self._counter = 0

    def enqueue(self, item, priority: float):
        self._heap.push((priority, self._counter, item))
        self._counter += 1

    def dequeue(self):
        priority, _, item = self._heap.pop()
        return item, priority

    def peek(self):
        priority, _, item = self._heap.peek()
        return item, priority

    def __len__(self):
        return len(self._heap)

    def __bool__(self):
        return bool(self._heap)

    def __repr__(self):
        return f"PriorityQueue(size={len(self)})"