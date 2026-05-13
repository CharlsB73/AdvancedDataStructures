"""
Tests for MinHeap, MaxHeap, PriorityQueue
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
import random
from Classes.heap import MinHeap, MaxHeap, PriorityQueue


class TestMinHeap(unittest.TestCase):

    def test_push_and_pop_order(self):
        h = MinHeap()
        for v in [5, 1, 3, 9, 2]:
            h.push(v)
        result = [h.pop() for _ in range(len(h))]  # need to pop all
        # rebuild
        h2 = MinHeap()
        for v in [5, 1, 3, 9, 2]:
            h2.push(v)
        result = [h2.pop() for _ in range(5)]
        self.assertEqual(result, sorted([5, 1, 3, 9, 2]))

    def test_peek_does_not_remove(self):
        h = MinHeap()
        h.push(7)
        h.push(3)
        self.assertEqual(h.peek(), 3)
        self.assertEqual(len(h), 2)

    def test_heapify(self):
        data = [9, 4, 7, 1, 8, 2, 5]
        h = MinHeap.heapify(data)
        result = [h.pop() for _ in range(len(data))]
        self.assertEqual(result, sorted(data))

    def test_heapsort(self):
        data = random.sample(range(1000), 50)
        h = MinHeap.heapify(data)
        self.assertEqual(h.heapsort(), sorted(data))

    def test_empty_pop_raises(self):
        h = MinHeap()
        with self.assertRaises(IndexError):
            h.pop()

    def test_empty_peek_raises(self):
        h = MinHeap()
        with self.assertRaises(IndexError):
            h.peek()

    def test_single_element(self):
        h = MinHeap()
        h.push(42)
        self.assertEqual(h.peek(), 42)
        self.assertEqual(h.pop(), 42)
        self.assertEqual(len(h), 0)

    def test_duplicate_values(self):
        h = MinHeap()
        for v in [3, 3, 3, 1, 1]:
            h.push(v)
        result = [h.pop() for _ in range(5)]
        self.assertEqual(result, [1, 1, 3, 3, 3])

    def test_large_random(self):
        data = random.sample(range(100000), 1000)
        h = MinHeap.heapify(data)
        result = [h.pop() for _ in range(len(data))]
        self.assertEqual(result, sorted(data))


class TestMaxHeap(unittest.TestCase):

    def test_push_and_pop_order(self):
        h = MaxHeap()
        for v in [5, 1, 3, 9, 2]:
            h.push(v)
        result = [h.pop() for _ in range(5)]
        self.assertEqual(result, sorted([5, 1, 3, 9, 2], reverse=True))

    def test_heapsort_descending(self):
        data = random.sample(range(1000), 50)
        h = MaxHeap.heapify(data)
        self.assertEqual(h.heapsort(), sorted(data, reverse=True))


class TestPriorityQueue(unittest.TestCase):

    def test_dequeue_order(self):
        pq = PriorityQueue()
        pq.enqueue("low",    priority=10)
        pq.enqueue("high",   priority=1)
        pq.enqueue("medium", priority=5)
        item, _ = pq.dequeue()
        self.assertEqual(item, "high")
        item, _ = pq.dequeue()
        self.assertEqual(item, "medium")

    def test_peek(self):
        pq = PriorityQueue()
        pq.enqueue("task", priority=3)
        item, priority = pq.peek()
        self.assertEqual(item, "task")
        self.assertEqual(priority, 3)
        self.assertEqual(len(pq), 1)

    def test_equal_priorities_fifo_ish(self):
        """Items with same priority should both be retrievable."""
        pq = PriorityQueue()
        pq.enqueue("A", priority=1)
        pq.enqueue("B", priority=1)
        items = {pq.dequeue()[0], pq.dequeue()[0]}
        self.assertEqual(items, {"A", "B"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
