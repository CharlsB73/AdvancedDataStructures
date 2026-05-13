"""
Bloom Filter — Probabilistic Membership Structure
Space-efficient set that allows false positives but never false negatives.
Intuition: k hash functions each "vote" on whether an element is present.

False positive probability: (1 - e^{-kn/m})^k
where m = bit array size, n = number of elements, k = number of hash functions.
"""

import math
import mmh3       # MurmurHash3 — pip install mmh3
from bitarray import bitarray   # pip install bitarray


class BloomFilter:
    """
    Standard Bloom Filter.

    Optimal parameters given expected n elements and desired false-positive
    rate ε:
        m = -n * ln(ε) / (ln 2)^2   (bit array size)
        k = (m/n) * ln 2             (number of hash functions)
    """

    def __init__(self, capacity: int, false_positive_rate: float = 0.01):
        """
        Args:
            capacity: Expected number of elements to be inserted.
            false_positive_rate: Acceptable probability of a false positive.
        """
        if not (0 < false_positive_rate < 1):
            raise ValueError("false_positive_rate must be in (0, 1)")

        self.capacity = capacity
        self.false_positive_rate = false_positive_rate

        # Optimal bit array size
        self._m = self._optimal_m(capacity, false_positive_rate)
        # Optimal number of hash functions
        self._k = self._optimal_k(self._m, capacity)

        self._bits = bitarray(self._m)
        self._bits.setall(0)
        self._count = 0

    @staticmethod
    def _optimal_m(n: int, p: float) -> int:
        m = -(n * math.log(p)) / (math.log(2) ** 2)
        return int(math.ceil(m))

    @staticmethod
    def _optimal_k(m: int, n: int) -> int:
        k = (m / n) * math.log(2)
        return max(1, int(round(k)))

    def _hashes(self, item):
        """Generate k independent hash indices via double hashing."""
        h1 = mmh3.hash(str(item), 0, signed=False)
        h2 = mmh3.hash(str(item), 1, signed=False)
        for i in range(self._k):
            yield (h1 + i * h2) % self._m

    def add(self, item):
        """Add item to the filter. O(k)."""
        for idx in self._hashes(item):
            self._bits[idx] = 1
        self._count += 1

    def __contains__(self, item) -> bool:
        """
        Check membership. O(k).
        Returns True  → item *probably* in set (may be false positive)
        Returns False → item is *definitely not* in set
        """
        return all(self._bits[idx] for idx in self._hashes(item))

    @property
    def estimated_fpr(self) -> float:
        """Current estimated false positive rate given elements inserted."""
        if self._count == 0:
            return 0.0
        return (1 - math.exp(-self._k * self._count / self._m)) ** self._k

    @property
    def fill_ratio(self) -> float:
        return self._bits.count(1) / self._m

    def __len__(self):
        return self._count

    def __repr__(self):
        return (
            f"BloomFilter(capacity={self.capacity}, "
            f"m={self._m}, k={self._k}, "
            f"count={self._count}, "
            f"est_fpr={self.estimated_fpr:.4%})"
        )


class CountingBloomFilter:
    """
    Counting Bloom Filter — supports deletions by using counters instead
    of bits. Uses 4x more memory but allows remove().
    """

    def __init__(self, capacity: int, false_positive_rate: float = 0.01):
        self.capacity = capacity
        self._m = BloomFilter._optimal_m(capacity, false_positive_rate)
        self._k = BloomFilter._optimal_k(self._m, capacity)
        self._counters = [0] * self._m
        self._count = 0

    def _hashes(self, item):
        h1 = mmh3.hash(str(item), 0, signed=False)
        h2 = mmh3.hash(str(item), 1, signed=False)
        for i in range(self._k):
            yield (h1 + i * h2) % self._m

    def add(self, item):
        for idx in self._hashes(item):
            self._counters[idx] += 1
        self._count += 1

    def remove(self, item):
        """Remove item (only safe if item was actually added)."""
        if item not in self:
            raise KeyError(f"{item} not (probably) in filter")
        for idx in self._hashes(item):
            self._counters[idx] = max(0, self._counters[idx] - 1)
        self._count -= 1

    def __contains__(self, item) -> bool:
        return all(self._counters[idx] > 0 for idx in self._hashes(item))

    def __len__(self):
        return self._count

    def __repr__(self):
        return f"CountingBloomFilter(capacity={self.capacity}, count={self._count})"
