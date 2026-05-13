"""
AVL Tree — Self-Balancing Binary Search Tree
Guarantees O(log n) for insert, delete, and search.
"""

class AVLNode:
    def __init__(self, key, value=None):
        self.key = key
        self.value = value
        self.left = None
        self.right = None
        self.height = 1


class AVLTree:
    """
    AVL Tree with automatic rebalancing via rotations.
    Invariant: |height(left) - height(right)| <= 1 for every node.
    """

    # ── helpers ──────────────────────────────────────────────────────────────

    def _height(self, node):
        return node.height if node else 0

    def _balance_factor(self, node):
        return self._height(node.left) - self._height(node.right) if node else 0

    def _update_height(self, node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    # ── rotations ────────────────────────────────────────────────────────────

    def _rotate_right(self, y):
        """Right rotation around y.  Used when left subtree is heavy."""
        x = y.left
        T2 = x.right
        x.right = y
        y.left = T2
        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x):
        """Left rotation around x.  Used when right subtree is heavy."""
        y = x.right
        T2 = y.left
        y.left = x
        x.right = T2
        self._update_height(x)
        self._update_height(y)
        return y

    def _rebalance(self, node):
        self._update_height(node)
        bf = self._balance_factor(node)

        # Left-Left
        if bf > 1 and self._balance_factor(node.left) >= 0:
            return self._rotate_right(node)
        # Left-Right
        if bf > 1 and self._balance_factor(node.left) < 0:
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        # Right-Right
        if bf < -1 and self._balance_factor(node.right) <= 0:
            return self._rotate_left(node)
        # Right-Left
        if bf < -1 and self._balance_factor(node.right) > 0:
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    # ── public API ───────────────────────────────────────────────────────────

    def __init__(self):
        self._root = None
        self._size = 0

    def insert(self, key, value=None):
        """Insert key (and optional value). O(log n)."""
        self._root = self._insert(self._root, key, value)
        self._size += 1

    def _insert(self, node, key, value):
        if not node:
            return AVLNode(key, value)
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif key > node.key:
            node.right = self._insert(node.right, key, value)
        else:
            node.value = value   # update existing
            self._size -= 1      # cancel the +1 in insert()
            return node
        return self._rebalance(node)

    def delete(self, key):
        """Remove key. O(log n)."""
        self._root, deleted = self._delete(self._root, key)
        if deleted:
            self._size -= 1

    def _delete(self, node, key):
        if not node:
            return node, False
        deleted = False
        if key < node.key:
            node.left, deleted = self._delete(node.left, key)
        elif key > node.key:
            node.right, deleted = self._delete(node.right, key)
        else:
            deleted = True
            if not node.left:
                return node.right, deleted
            if not node.right:
                return node.left, deleted
            # Replace with in-order successor (smallest in right subtree)
            successor = self._min_node(node.right)
            node.key, node.value = successor.key, successor.value
            node.right, _ = self._delete(node.right, successor.key)
        return self._rebalance(node), deleted

    def search(self, key):
        """Return value for key, or None. O(log n)."""
        node = self._search(self._root, key)
        return node.value if node else None

    def _search(self, node, key):
        if not node or node.key == key:
            return node
        return self._search(node.left if key < node.key else node.right, key)

    def _min_node(self, node):
        while node.left:
            node = node.left
        return node

    def inorder(self):
        """Return sorted list of (key, value) pairs."""
        result = []
        self._inorder(self._root, result)
        return result

    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append((node.key, node.value))
            self._inorder(node.right, result)

    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self._search(self._root, key) is not None

    def __repr__(self):
        return f"AVLTree(size={self._size}, height={self._height(self._root)})"
