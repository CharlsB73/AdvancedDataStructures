"""
App: Social Network Analyzer
Uses: Graph (BFS, DFS, connected components, shortest path)

Models a social network where users are vertices and friendships are edges.
Computes degrees of separation, mutual friends, community detection, etc.
"""

import sys
import os

from Classes.graph import Graph
from collections import defaultdict


class SocialNetwork:
    """
    Undirected graph where vertices = users, edges = friendships.
    """

    def __init__(self, name: str = "Network"):
        self.name = name
        self._graph = Graph(directed=False)
        self._profiles: dict[str, dict] = {}

    # ── user management ───────────────────────────────────────────────────

    def add_user(self, username: str, **profile_data):
        self._graph.add_vertex(username)
        self._profiles[username] = {"username": username, **profile_data}
        print(f"  + User '{username}' joined.")

    def add_friendship(self, u: str, v: str):
        self._graph.add_edge(u, v)
        print(f"  ♥ {u} ↔ {v} are now friends.")

    # ── queries ──────────────────────────────────────────────────────────

    def degrees_of_separation(self, user1: str, user2: str) -> tuple[int, list]:
        """
        How many steps between two users? Uses BFS (unweighted shortest path).
        Famous result: six degrees of separation in real social networks.
        """
        path = self._graph.shortest_path_bfs(user1, user2)
        if path is None:
            return -1, []
        return len(path) - 1, path

    def mutual_friends(self, u: str, v: str) -> set:
        """Common neighbors of u and v."""
        friends_u = {nb for nb, _ in self._graph._adj[u]}
        friends_v = {nb for nb, _ in self._graph._adj[v]}
        return friends_u & friends_v

    def friend_suggestions(self, user: str, limit: int = 5) -> list[str]:
        """
        Suggest friends-of-friends (not already friends).
        Ranked by number of mutual friends.
        """
        direct = {nb for nb, _ in self._graph._adj[user]} | {user}
        scores: dict[str, int] = defaultdict(int)
        for friend in direct - {user}:
            for fof, _ in self._graph._adj[friend]:
                if fof not in direct:
                    scores[fof] += 1
        return sorted(scores, key=scores.get, reverse=True)[:limit]

    def communities(self) -> list[set]:
        """
        Detect communities as connected components.
        In a real network these would be tightly connected clusters.
        """
        return self._graph.connected_components()

    def most_connected(self, top_n: int = 3) -> list[tuple[str, int]]:
        """Return users sorted by friend count (degree centrality)."""
        degrees = [(u, len(list(self._graph._adj[u])))
                   for u in self._graph.vertices]
        return sorted(degrees, key=lambda x: x[1], reverse=True)[:top_n]

    def influence_score(self, user: str) -> dict:
        """
        BFS-based reachability: how many users are reachable within k hops?
        Rough proxy for influence / information spread.
        """
        reachable = self._graph.bfs(user)
        return {
            "user": user,
            "total_reachable": len(reachable) - 1,
            "direct_friends": len(list(self._graph._adj[user])),
            "reach_ratio": (len(reachable) - 1) / max(1, len(self._graph.vertices) - 1)
        }

    def print_stats(self):
        print(f"\n{'═'*50}")
        print(f"  {self.name} Statistics")
        print(f"{'═'*50}")
        print(f"  Users:       {len(self._graph.vertices)}")
        print(f"  Friendships: {len(self._graph.edges) // 2}")
        comms = self.communities()
        print(f"  Communities: {len(comms)}")
        print(f"\n  Top Connected:")
        for user, degree in self.most_connected():
            print(f"    {user}: {degree} friends")


# ── demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    net = SocialNetwork("TinyBook")

    users = ["Alice", "Bob", "Carol", "Dave", "Eve", "Frank", "Grace"]
    for u in users:
        net.add_user(u)

    print()
    friendships = [
        ("Alice", "Bob"), ("Alice", "Carol"), ("Bob", "Dave"),
        ("Carol", "Dave"), ("Dave", "Eve"), ("Frank", "Grace"),
    ]
    for u, v in friendships:
        net.add_friendship(u, v)

    net.print_stats()

    print("\n── Degrees of Separation ──")
    for pair in [("Alice", "Eve"), ("Alice", "Grace"), ("Bob", "Eve")]:
        deg, path = net.degrees_of_separation(*pair)
        if deg == -1:
            print(f"  {pair[0]} ↔ {pair[1]}: Not connected")
        else:
            print(f"  {pair[0]} ↔ {pair[1]}: {deg} degrees — {' → '.join(path)}")

    print("\n── Mutual Friends ──")
    print(f"  Alice & Dave share: {net.mutual_friends('Alice', 'Dave')}")

    print("\n── Friend Suggestions for Alice ──")
    print(f"  {net.friend_suggestions('Alice')}")

    print("\n── Influence Score ──")
    for user in ["Alice", "Frank"]:
        score = net.influence_score(user)
        print(f"  {user}: reaches {score['total_reachable']} users "
              f"({score['reach_ratio']:.0%} of network)")
