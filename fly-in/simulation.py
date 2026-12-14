from algorithm import Graph
from classes import ZoneType
import heapq


class Simulation:
    def __init__(self, nb_drones: int, graph: Graph) -> None:
        self.nb_drones: int = nb_drones
        self.graph: Graph = graph
        self.dict_zone_turn: dict[tuple[str, int], int] = {}
        self.dict_conn_turn: dict[tuple[str, int], int] = {}

    def moves_from(self, zone: str, turn: int
                   ) -> list[dict[str, str | int | None]]:
        """Returns a list of all possible movements for a drone that is in
        the zone zone on turn turn. does not physically move the drone
        and does not change its path. It simply identifies possibilities."""
        valid_moves: list[dict[str, str | int | None]] = []
        zone_obj = self.graph.zones_by_name[zone]
        next_turn = turn + 1
        key = (zone, next_turn)
        drones = self.dict_zone_turn.get(key, 0)
        if zone_obj.has_room(drones):
            valid_moves.append({
                "dest": zone,
                "turn": next_turn,
                "conn": None
            })
        for conn in self.graph.adj_list[zone]:
            other_side = conn.other_end(zone)
            other_zone = self.graph.zones_by_name[other_side]
            key = (conn.name, next_turn)
            total = self.dict_conn_turn.get(key, 0)
            if conn.has_room(total):
                if other_zone.typezone == ZoneType.RESTRICTED:
                    restricted_turn = next_turn + 1
                    key = (conn.name, restricted_turn)
                    total = self.dict_conn_turn.get(key, 0)
                    if conn.has_room(total):
                        key = (other_side, restricted_turn)
                        drones = self.dict_zone_turn.get(key, 0)
                        if other_zone.has_room(drones):
                            valid_moves.append({
                                "dest": other_side,
                                "turn": restricted_turn,
                                "conn": conn.name
                            })
                else:
                    key = (other_side, next_turn)
                    drones = self.dict_zone_turn.get(key, 0)
                    if other_zone.has_room(drones):
                        valid_moves.append({
                            "dest": other_side,
                            "turn": next_turn,
                            "conn": conn.name
                        })
        return valid_moves

    def plan_drone(self) -> None:
        pq = list[tuple[int, int, str]] = []
        start = self.graph.start


    def reserve(self) -> None:
        pass
