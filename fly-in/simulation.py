"""Plan every drone on a booking calendar and build the turn-by-turn moves."""
import heapq
from typing import NamedTuple
from algorithm import Graph
from classes import Drone, ZoneType, ZoneStatus


class Move(NamedTuple):
    """A possible move: destination, arrival turn, connection used."""
    dest: str
    turn: int
    conn: str | None


class Simulation:
    """Plan the drones one after the other.

    Every drone books the zones and the connections it uses, turn by turn.
    The next drone is planned on what is still free, so no capacity is ever
    exceeded and the drones never block each other.
    """

    def __init__(self, nb_drones: int, graph: Graph) -> None:
        """Prepare the empty calendar."""
        self.nb_drones: int = nb_drones
        self.graph: Graph = graph
        self.limit: int = 4 * (len(graph.zones) + nb_drones) + 10
        self.dict_zone_turn: dict[tuple[str, int], int] = {}
        self.dict_conn_turn: dict[tuple[str, int], int] = {}
        self.dict_moves: dict[int, list[str]] = {}
        self.timelines: list[list[tuple[str, str | None]]] = []
        self.snapshots: list[list[tuple[str, str | None]]] = []
        self.total_turns: int = 0

    def moves_from(self, zone: str, turn: int) -> list[Move]:
        """Return the moves possible for a drone that is in `zone` at the
        end of `turn`. It only reads the calendar, it changes nothing."""
        valid_moves: list[Move] = []
        zone_obj = self.graph.zones_by_name[zone]
        next_turn = turn + 1
        drones = self.dict_zone_turn.get((zone, next_turn), 0)
        if zone_obj.has_room(drones):
            valid_moves.append(Move(zone, next_turn, None))
        for conn in self.graph.adj_list[zone]:
            other_side = conn.other_end(zone)
            other_zone = self.graph.zones_by_name[other_side]
            total = self.dict_conn_turn.get((conn.name, next_turn), 0)
            if not conn.has_room(total):
                continue
            if other_zone.typezone == ZoneType.RESTRICTED:
                arrival = next_turn + 1
                total = self.dict_conn_turn.get((conn.name, arrival), 0)
                if not conn.has_room(total):
                    continue
            else:
                arrival = next_turn
            drones = self.dict_zone_turn.get((other_side, arrival), 0)
            if other_zone.has_room(drones):
                valid_moves.append(Move(other_side, arrival, conn.name))
        return valid_moves

    def plan_drone(self) -> tuple[list[tuple[str, int]], list[str | None]]:
        """Find the route that arrives first, waiting when it is needed.
        Return the (zone, turn) steps and the connection used by each step."""
        start = self.graph.start
        pq: list[tuple[int, int, str]] = [(0, 0, start)]
        best_cost: dict[tuple[str, int], int] = {(start, 0): 0}
        previous: dict[tuple[str, int],
                       tuple[tuple[str, int], str | None]] = {}
        done: set[tuple[str, int]] = set()
        while pq:
            turno, priority_cost, zone = heapq.heappop(pq)
            if (zone, turno) in done:
                continue
            done.add((zone, turno))
            if zone == self.graph.end:
                return self.rebuild(previous, (zone, turno))
            if turno >= self.limit:
                continue
            for move in self.moves_from(zone, turno):
                new_key = (move.dest, move.turn)
                extra = 0
                if move.conn is not None:
                    extra = self.graph.zones_by_name[move.dest].get_priority()
                new_cost = priority_cost + extra
                new_best_cost = best_cost.get(new_key)
                if new_best_cost is None or new_cost < new_best_cost:
                    best_cost[new_key] = new_cost
                    previous[new_key] = ((zone, turno), move.conn)
                    heapq.heappush(pq, (move.turn, new_cost, move.dest))
        raise ValueError("no route found for the drones")

    @staticmethod
    def rebuild(previous: dict[tuple[str, int],
                               tuple[tuple[str, int], str | None]],
                last: tuple[str, int]
                ) -> tuple[list[tuple[str, int]], list[str | None]]:
        """Walk back from the last step to the start."""
        path = [last]
        connections: list[str | None] = []
        state = last
        while state in previous:
            before, conn = previous[state]
            path.append(before)
            connections.append(conn)
            state = before
        path.reverse()
        connections.reverse()
        return path, connections

    def add_move(self, turn: int, token: str) -> None:
        """Write a move in the line of its turn."""
        self.dict_moves.setdefault(turn, []).append(token)

    def book(self, table: dict[tuple[str, int], int], name: str,
             turn: int) -> None:
        """Add one drone to a calendar table."""
        table[(name, turn)] = table.get((name, turn), 0) + 1

    def reserve(self, id_drone: int, path: list[tuple[str, int]],
                connections: list[str | None]) -> None:
        """Book zones and connections of a drone and write its moves."""
        zones = self.graph.zones_by_name
        timeline: list[tuple[str, str | None]] = [(self.graph.start, None)]
        for zone, turn in path:
            if zones[zone].status == ZoneStatus.HUB:
                self.book(self.dict_zone_turn, zone, turn)
        for index, connection in enumerate(connections):
            start_zone, start_turn = path[index]
            dest_zone, dest_turn = path[index + 1]
            if connection is None:
                timeline.append((dest_zone, None))
                continue
            if zones[dest_zone].typezone == ZoneType.RESTRICTED:
                for t in (start_turn + 1, dest_turn):
                    self.book(self.dict_conn_turn, connection, t)
                self.add_move(start_turn + 1, f"D{id_drone}-{connection}")
                timeline.append((start_zone, connection))
            else:
                self.book(self.dict_conn_turn, connection, dest_turn)
            self.add_move(dest_turn, f"D{id_drone}-{dest_zone}")
            timeline.append((dest_zone, None))
        self.timelines.append(timeline)

    def run(self) -> None:
        """Plan and book all the drones, then build the snapshots."""
        for id_drone in range(self.nb_drones):
            path, connections = self.plan_drone()
            self.reserve(id_drone + 1, path, connections)
        self.total_turns = max(len(t) for t in self.timelines) - 1
        end = self.graph.end
        self.snapshots = [[] for _ in range(self.total_turns + 1)]
        for timeline in self.timelines:
            for moment in range(self.total_turns + 1):
                if moment < len(timeline):
                    self.snapshots[moment].append(timeline[moment])
                else:
                    self.snapshots[moment].append((end, None))

    def output_lines(self, turn: int) -> None:
        """Return one line for every turn, as the subject asks."""
        print(" ".join(self.dict_moves.get(turn, [])))

    def apply_turn(self, drones: list[Drone], turn: int) -> None:
        """Put every drone where it is at the end of `turn`."""
        for drone, (zone, conn_name) in zip(drones, self.snapshots[turn]):
            drone.go_to_zone(zone)
            if conn_name is not None:
                drone.go_to_connection_from_zone(conn_name)

    # def count(self, turn):
    #     for zone in self.graph.zones_by_name.keys():
    #         count = 0
    #         for drone in self.snapshots[turn]:
    #             if drone[1] is None:
    #                 if drone[0] == zone:
    #                     count += 1
    #         print(f"{count}/{self.graph.zones_by_name[zone].max_drones}")

    def count(self, turn: int) -> None:
        print(f"\n--- TURN {turn} ---")
        for zone in self.graph.zones_by_name:
            count = 0
            for drone in self.snapshots[turn]:
                if drone[1] is None and drone[0] == zone:
                    count += 1
            if count > 0:
                zone_obj = self.graph.zones_by_name[zone]
                if zone_obj.status == ZoneStatus.HUB:
                    print(f"{zone}: {count}/{zone_obj.max_drones}")
                else:
                    print(f"{zone}: {count}")
