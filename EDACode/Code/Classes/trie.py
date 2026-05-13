"""
Trie (Prefix Tree)
O(L) insert, search, and delete where L = length of the key.
Ideal for autocomplete, spell checking, and IP routing.
"""

from __future__ import annotations
from collections import defaultdict

class _TrieNode:
    __slots__ = ("children", "is_end", "value", "count")

    def __init__(self):
        self.children: dict[str, _TrieNode] = {}
        self.is_end = False
        self.value = None    # optional associated value
        self.count = 0       # how many words pass through this node


class Trie:
    """
    Trie supporting insert, search, delete, prefix queries,
    and autocomplete with optional frequency ranking.
    """

    def __init__(self):
        self._root = _TrieNode()
        self._size = 0

    # ── core operations ───────────────────────────────────────────────────

    def insert(self, word: str, value=None):
        """Insert word. O(L)."""
        node = self._root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = _TrieNode()
            node = node.children[ch]
            node.count += 1
        if not node.is_end:
            self._size += 1
        node.is_end = True
        node.value = value

    def search(self, word: str) -> bool:
        """Return True if word is in the trie. O(L)."""
        node = self._node_at(word)
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """Return True if any word starts with prefix. O(L)."""
        return self._node_at(prefix) is not None

    def get_value(self, word: str):
        """Return value associated with word, or None."""
        node = self._node_at(word)
        return node.value if node and node.is_end else None

    def delete(self, word: str) -> bool:
        """Remove word. O(L)."""
        return self._delete(self._root, word, 0)

    def _delete(self, node: _TrieNode, word: str, depth: int) -> bool:
        if depth == len(word):
            if not node.is_end:
                return False
            node.is_end = False
            node.value = None
            self._size -= 1
            return True
        ch = word[depth]
        if ch not in node.children:
            return False
        deleted = self._delete(node.children[ch], word, depth + 1)
        if deleted:
            node.children[ch].count -= 1
            if node.children[ch].count == 0:
                del node.children[ch]
        return deleted

    # ── autocomplete / prefix queries ─────────────────────────────────────

    def autocomplete(self, prefix: str, max_results: int = 10) -> list[str]:
        """
        Return up to max_results words that start with prefix. O(L + R)
        where R is the number of results collected.
        """
        node = self._node_at(prefix)
        if node is None:
            return []
        results = []
        self._collect(node, list(prefix), results, max_results)
        return results

    def _collect(self, node: _TrieNode, path: list, results: list, limit: int):
        if len(results) >= limit:
            return
        if node.is_end:
            results.append("".join(path))
        for ch, child in sorted(node.children.items()):
            path.append(ch)
            self._collect(child, path, results, limit)
            path.pop()

    def words_with_prefix(self, prefix: str) -> list[str]:
        """Return all words with given prefix (no limit)."""
        return self.autocomplete(prefix, max_results=10**9)

    def count_words_with_prefix(self, prefix: str) -> int:
        """Count words sharing a prefix. O(L)."""
        node = self._node_at(prefix)
        return node.count if node else 0

    # ── helpers ───────────────────────────────────────────────────────────

    def _node_at(self, prefix: str) -> _TrieNode | None:
        node = self._root
        for ch in prefix:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def all_words(self) -> list[str]:
        return self.autocomplete("", max_results=10**9)

    def __contains__(self, word: str):  return self.search(word)
    def __len__(self):                  return self._size
    def __repr__(self):
        return f"Trie(words={self._size})"
