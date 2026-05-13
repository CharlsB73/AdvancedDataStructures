"""
App: City Route Planner
Uses: Graph (Dijkstra, BFS, MST via Kruskal/Prim)

Models a city map where intersections are vertices and roads are edges.
Finds shortest routes, builds minimum road networks, and detects
unreachable areas.
"""

import sys
import os

from Classes.graph import Graph


class CityMap:
    """
    City as a weighted undirected graph.
    Edge weights represent travel time in minutes.
    """

    def __init__(self, city_name: str = "City"):
        self.city_name = city_name
        self._graph = Graph(directed=False)
        self._coords: dict[str, tuple[float, float]] = {}

    def add_location(self, name: str, lat: float = 0.0, lon: float = 0.0):
        self._graph.add_vertex(name)
        self._coords[name] = (lat, lon)

    def add_road(self, u: str, v: str, travel_time_min: float):
        self._graph.add_edge(u, v, travel_time_min)

    def fastest_route(self, origin: str, destination: str) -> dict:
        """Dijkstra shortest path between two locations."""
        path, cost = self._graph.shortest_path_dijkstra(origin, destination)
        if path is None:
            return {"reachable": False, "origin": origin, "destination": destination}
        return {
            "reachable": True,
            "origin": origin,
            "destination": destination,
            "path": path,
            "total_time_min": cost,
            "stops": len(path) - 2,   # intermediate stops
        }

    def all_distances_from(self, origin: str) -> dict:
        """Dijkstra from one source to all others."""
        dist, _ = self._graph.dijkstra(origin)
        return {dest: t for dest, t in dist.items() if t != float("inf")}

    def minimum_road_network(self) -> dict:
        """
        Kruskal's MST — minimum total road length to connect all locations.
        Useful for city planning (minimize cable/pipe installation cost).
        """
        mst = self._graph.kruskal_mst()
        total = sum(w for _, _, w in mst)
        return {"edges": mst, "total_cost": total}

    def is_fully_connected(self) -> bool:
        return len(self._graph.connected_components()) == 1

    def print_route(self, result: dict):
        if not result["reachable"]:
            print(f"  ✗ No route from {result['origin']} to {result['destination']}")
            return
        print(f"  {result['origin']} → {result['destination']}")
        print(f"  Route: {' → '.join(result['path'])}")
        print(f"  Time:  {result['total_time_min']} min "
              f"({result['stops']} intermediate stops)")


# ── demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    city = CityMap("Metro City")

    locations = [
        "Airport", "Downtown", "University", "Hospital",
        "Mall", "Suburbs", "Station", "Park"
    ]
    for loc in locations:
        city.add_location(loc)

    roads = [
        ("Airport",    "Downtown",   45),
        ("Airport",    "Station",    30),
        ("Downtown",   "University", 10),
        ("Downtown",   "Hospital",   15),
        ("Downtown",   "Mall",       20),
        ("University", "Hospital",   8),
        ("Hospital",   "Park",       12),
        ("Mall",       "Suburbs",    25),
        ("Station",    "Downtown",   20),
        ("Station",    "Suburbs",    35),
        ("Park",       "Mall",       18),
    ]
    for u, v, t in roads:
        city.add_road(u, v, t)

    print(f"{'═'*55}")
    print(f"  {city.city_name} Route Planner")
    print(f"{'═'*55}")
    print(f"  Locations: {len(locations)}")
    print(f"  Roads: {len(roads)}")
    print(f"  Fully Connected: {city.is_fully_connected()}")

    print("\n── Fastest Routes ──")
    queries = [
        ("Airport", "University"),
        ("Airport", "Park"),
        ("Suburbs", "Hospital"),
    ]
    for origin, dest in queries:
        city.print_route(city.fastest_route(origin, dest))
        print()

    print("── All Distances from Downtown ──")
    distances = city.all_distances_from("Downtown")
    for dest, mins in sorted(distances.items(), key=lambda x: x[1]):
        if dest != "Downtown":
            print(f"  Downtown → {dest:<15} {mins:>4.0f} min")

    print("\n── Minimum Road Network (Kruskal MST) ──")
    mst_result = city.minimum_road_network()
    print(f"  Total cost: {mst_result['total_cost']} min")
    for u, v, w in sorted(mst_result["edges"], key=lambda e: e[2]):
        print(f"  {u} ↔ {v}: {w} min")
