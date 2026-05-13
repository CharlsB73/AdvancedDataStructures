"""
App: Autocomplete Engine
Uses: Trie + frequency tracking

Simulates a search engine autocomplete that:
  1. Indexes words with usage frequencies
  2. Returns top suggestions ranked by frequency
  3. Supports real-time prefix queries
"""

import sys
import os

from Classes.trie import Trie
from collections import defaultdict
import heapq


class AutocompleteEngine:
    """
    Autocomplete engine backed by a Trie.
    Tracks word frequencies and ranks suggestions accordingly.
    """

    def __init__(self):
        self._trie = Trie()
        self._freq: dict[str, int] = defaultdict(int)   # word → frequency

    def index(self, word: str, frequency: int = 1):
        """Add a word to the index with an optional initial frequency."""
        word = word.lower().strip()
        self._freq[word] += frequency
        self._trie.insert(word, value=self._freq[word])

    def index_text(self, text: str):
        """Parse and index all words from a block of text."""
        import re
        words = re.findall(r"[a-zA-Z]+", text)
        for word in words:
            self.index(word.lower())

    def search(self, prefix: str, top_n: int = 5) -> list[tuple[str, int]]:
        """
        Return top_n autocomplete suggestions for prefix,
        ranked by frequency (descending). O(L + P) where P = prefix matches.
        """
        prefix = prefix.lower().strip()
        candidates = self._trie.autocomplete(prefix, max_results=200)
        # Rank by frequency
        ranked = [(self._freq[w], w) for w in candidates]
        top = heapq.nlargest(top_n, ranked)
        return [(word, freq) for freq, word in top]

    def record_selection(self, word: str):
        """
        User selected this word — boost its frequency.
        Simulates learning from user behavior.
        """
        self.index(word, frequency=10)   # selections count more

    def suggest_corrections(self, word: str, max_dist: int = 1) -> list[str]:
        """
        Simple spell correction: suggest words within edit distance max_dist.
        Uses prefix filtering to prune the search space.
        """
        # Try deleting each character and see if prefix exists
        corrections = set()
        word = word.lower()
        # Deletions
        for i in range(len(word)):
            candidate = word[:i] + word[i+1:]
            if self._trie.search(candidate):
                corrections.add(candidate)
            # Also check as prefix
            suggestions = self._trie.autocomplete(candidate, max_results=3)
            corrections.update(suggestions)
        # Transpositions
        for i in range(len(word) - 1):
            swapped = list(word)
            swapped[i], swapped[i+1] = swapped[i+1], swapped[i]
            candidate = "".join(swapped)
            if self._trie.search(candidate):
                corrections.add(candidate)
        return sorted(corrections - {word})[:10]

    def stats(self):
        print(f"\n── Autocomplete Engine Stats ──")
        print(f"  Indexed words: {len(self._trie)}")
        print(f"  Unique words:  {len(self._freq)}")
        top = heapq.nlargest(5, self._freq.items(), key=lambda x: x[1])
        print(f"  Top 5 words:   {top}")


# ── demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    engine = AutocompleteEngine()

    # Index a sample corpus
    corpus = """
    python programming language data structures algorithms binary tree
    graph search depth first breadth first dynamic programming recursion
    hash table linked list stack queue priority queue heap sort merge sort
    quick sort binary search tree avl tree red black tree bloom filter
    skip list trie prefix tree python developer software engineer
    data science machine learning deep learning neural network
    python pandas numpy scipy matplotlib seaborn sklearn tensorflow pytorch
    """

    print("Indexing corpus...")
    engine.index_text(corpus)

    # Manually boost common search terms
    for word, freq in [("python", 100), ("data", 80), ("programming", 60),
                       ("tree", 50), ("graph", 45), ("search", 40)]:
        engine.index(word, frequency=freq)

    engine.stats()

    print("\n── Autocomplete Queries ──")
    for prefix in ["py", "da", "tr", "bl", "so"]:
        results = engine.search(prefix, top_n=5)
        print(f"\n  '{prefix}' →")
        for word, freq in results:
            print(f"    {word:25s} (freq: {freq})")

    print("\n── Spell Correction ──")
    for typo in ["pytohn", "algoritm", "serach"]:
        corrections = engine.suggest_corrections(typo)
        print(f"  '{typo}' → {corrections[:4]}")

    print("\n── Simulating User Selection ──")
    engine.record_selection("python")
    engine.record_selection("python")
    results = engine.search("py", top_n=3)
    print(f"  After boosting 'python': {[w for w, _ in results]}")
