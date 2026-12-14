from collections import defaultdict
from classes import Zone, Connection
import heapq


class Graph:
    """Class that represents the algorithm, and his final path"""

    def __init__(self, zone: list[Zone], connection: list[Connection],
                 start: str, end: str) -> None:
        """This method initialize the variables utilized in this class"""
        self.zones: list[Zone] = zone
        self.connections: list[Connection] = connection
        self.zones_by_name: dict[str, Zone] = {z.name: z for z in self.zones}
        self.start: str = start
        self.end: str = end
        self.previous: dict[str, str | None] = {}
        self.path: list[str] = []
        self.adj_list: dict[str, list[Connection]] = self.build_adjacency()
        self.dist: dict[str, float] = self.dijkstra()

    def build_adjacency(self) -> dict[str, list[Connection]]:
        """Creation of the adjacency list passed at the algorithm.
        It contains all the zones and connections of the map"""
        name_zone: dict[str, list[Connection]] = defaultdict(list)
        for c in self.connections:
            first: Zone = self.zones_by_name[c.zone1]
            second: Zone = self.zones_by_name[c.zone2]
            if first.is_blocked() or second.is_blocked():
                continue
            name_zone[c.zone1].append(c)
            name_zone[c.zone2].append(c)
        print(self.zones_by_name)
        return name_zone

    def dijkstra(self) -> dict[str, float]:
        """Implementation of the algorithm. It find the better path,
        check the zone's types (restricted, blocked), and returns the path
        like a dict"""
        pq: list[tuple[float, int, str]] = []
        dist: dict[str, float] = {}
        previous: dict[str, str | None] = {}
        for name in self.zones_by_name:
            dist[name] = float('inf')
            previous[name] = None
        dist[self.start] = 0
        heapq.heappush(pq, (0, self.zones_by_name[self.start].get_priority(),
                            self.start))
        if self.zones_by_name[self.end].is_blocked():
            raise ValueError("END_HUB is blocked")
        while pq:
            total_cost, _, actual_zone = heapq.heappop(pq)
            if total_cost > dist[actual_zone]:
                continue
            for x in self.adj_list[actual_zone]:
                if self.zones_by_name[actual_zone].is_blocked():
                    raise ValueError(f"{self.zones_by_name[actual_zone]}"
                                     "is blocked")
                v = x.other_end(actual_zone)
                weight = self.zones_by_name[v].move_cost()
                if dist[v] > total_cost + weight:
                    previous[v] = actual_zone
                    dist[v] = total_cost + weight
                    heapq.heappush(pq, (dist[v],
                                        self.zones_by_name[v].get_priority(),
                                        v))
        self.previous = previous
        self.path = self.return_path()
        return dist

    def return_path(self) -> list[str]:
        """This method returns the path given by Dijkstra and converts it
        into a list"""
        path: list[str] = []
        current: str | None = self.end
        while current:
            path.append(current)
            current = self.previous[current]
        path.reverse()
        return path
