import pygame
from algorithm import Graph
from classes import ZoneType, ZoneStatus
import heapq


class Rettangolo:
    def __init__(self, coord: tuple[int, int] = (960, 540),
                 screen_size: tuple[int, int] = (1920, 1080)):
        self.x = coord[0]
        self.y = coord[1]
        self.screen_size = screen_size
        self.speed_x = 0
        self.speed_y = 0
        self.rect = pygame.rect.Rect(0, 0, 50, 50)
        self.rect.center = (self.x, self.y)

    def set_speed(self, hor_speed: int, vert_speed: int):
        self.speed_x = hor_speed
        self.speed_y = vert_speed
        self.rect.center = (self.x, self.y)

    def move(self):
        self.x += self.speed_x
        self.y += self.speed_y
        if self.x < 0:
            self.x = self.screen_size[0]
        if self.y < 0:
            self.y = self.screen_size[1]
        if self.x > self.screen_size[0]:
            self.x = 0
        if self.y > self.screen_size[1]:
            self.y = 0
        self.rect.center = (self.x, self.y)


def main():
    pygame.init()
    display = pygame.display.set_mode((1920, 1080))
    clock = pygame.time.Clock()
    rettangolo = Rettangolo()
    running = True
    # dt = 0
    # tempo_passato = 0
    # progresso = 0

    while running:
        display.fill((230, 210, 220))
        pygame.draw.rect(display, (150, 110, 130), rettangolo.rect)
        rettangolo.move()
        pygame.display.flip()
        # tempo_passato += dt
        # tempo_totale = 200
        # progresso = tempo_passato / tempo_totale
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                if event.key == pygame.K_UP:
                    rettangolo.set_speed(0, -2)
                if event.key == pygame.K_DOWN:
                    rettangolo.set_speed(0, 2)
                if event.key == pygame.K_RIGHT:
                    rettangolo.set_speed(2, 0)
                if event.key == pygame.K_LEFT:
                    rettangolo.set_speed(-2, 0)
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_UP:
                    rettangolo.set_speed(0, 0)
                if event.key == pygame.K_DOWN:
                    rettangolo.set_speed(0, 0)
                if event.key == pygame.K_RIGHT:
                    rettangolo.set_speed(0, 0)
                if event.key == pygame.K_LEFT:
                    rettangolo.set_speed(0, 0)
        clock.tick(120)
    pygame.quit()


if __name__ == "__main__":
    main()


class Simulation:
    def __init__(self, nb_drones: int, graph: Graph) -> None:
        self.nb_drones: int = nb_drones
        self.graph: Graph = graph
        self.dict_zone_turn: dict[tuple[str, int], int] = {}
        self.dict_conn_turn: dict[tuple[str, int], int] = {}
        self.path_connections: list[str | None] = []
        self.path_of_drone: list[tuple[str, int]] = self.plan_drone()
        self.dict_moves: dict[int, list[str]] = {}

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

    def plan_drone(self) -> list[tuple[str, int]]:
        pq: list[tuple[int, int, str]] = []
        best_cost: dict[tuple[str, int], int] = {}
        previous: dict[
                        tuple[str, int],
                        tuple[tuple[str, int], str | None] | None
                    ] = {}
        tmp: list[tuple[str, int]] = []
        turn: int = 0
        start = self.graph.start
        key = (start, turn)
        best_cost[key] = 0
        heapq.heappush(pq, (
            turn,
            self.graph.zones_by_name[start].get_priority(),
            start
        ))
        previous[key] = None
        while pq:
            turno, priority_cost, zone = heapq.heappop(pq)
            # Ricostruzione del percorso quando raggiungiamo la destinazione
            if zone == self.graph.end:
                key = (zone, turno)
                tmp.append((zone, turno))
                prev_state = previous.get(key)
                while prev_state is not None:
                    previous_state = prev_state[0]
                    tmp.append(previous_state)
                    self.path_connections.append(prev_state[1])
                    prev_state = previous.get(previous_state)
                tmp.reverse()
                self.path_connections.reverse()
                return tmp
            for move in self.moves_from(zone, turno):
                dest = move["dest"]
                move_turn = move["turn"]
                conn = move["conn"]
                new_key = (dest, move_turn)
                new_cost = (priority_cost +
                            self.graph.zones_by_name[dest].get_priority())
                new_best_cost = best_cost.get(new_key)
                if new_best_cost is None or new_cost < new_best_cost:
                    best_cost[new_key] = new_cost
                    previous[new_key] = ((zone, turno), conn)
                    heapq.heappush(
                        pq,
                        (move_turn, new_cost, dest)
                    )
        return []

    def reserve(self, id_drone: int) -> None:
        for zone, turn in self.path_of_drone:
            zone_obj = self.graph.zones_by_name[zone]
            if (zone_obj.typezone in (ZoneType.NORMAL, ZoneType.PRIORITY) and
                zone_obj.status not in (ZoneStatus.START_HUB,
                                        ZoneStatus.END_HUB)):
                number_of_drones = self.dict_zone_turn.get((zone, turn), 0) + 1
                self.dict_zone_turn[(zone, turn)] = number_of_drones
        for index, connection in enumerate(self.path_connections):
            start_zone, start_turn = self.path_of_drone[index]
            dest_zone, dest_turn = self.path_of_drone[index + 1]
            if connection is None:
                continue
            dest_zone_obj = self.graph.zones_by_name[dest_zone]
            if dest_zone_obj.typezone == ZoneType.RESTRICTED:
                # La connessione è occupata nel turno di partenza e di arrivo
                for t in (start_turn, dest_turn):
                    key = (connection, t)
                    self.dict_conn_turn[key] = (self.dict_conn_turn.get(key, 0)
                                                + 1)
                moves = self.dict_moves.get(start_turn, [])
                moves.append(f"D{id_drone}-{connection}")
                self.dict_moves[start_turn] = moves
            else:
                key = (connection, dest_turn)
                self.dict_conn_turn[key] = self.dict_conn_turn.get(key, 0) + 1
            moves = self.dict_moves.get(dest_turn, [])
            moves.append(f"D{id_drone}-{dest_zone}")
            self.dict_moves[dest_turn] = moves
