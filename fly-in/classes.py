from enum import Enum


class ZoneType(Enum):
    """Creation of enum variables for zone type"""
    RESTRICTED = "restricted"
    NORMAL = "normal"
    BLOCKED = "blocked"
    PRIORITY = "priority"


class ZoneStatus(Enum):
    """Create of enum variables for simulation drone status"""
    START_HUB = "start_hub"
    END_HUB = "end_hub"
    HUB = "hub"


class Drone:
    """This class represents the info about a Drone"""

    def __init__(self, drone_id: int, start: str) -> None:
        self.drone_id: int = drone_id  # indice del drone
        self.zone: str = start  # mi dice il nome della zona in cui si trova
        self.connection: str | None = None
        # ^ mi dice il nome della connessione in cui si trova

    def __str__(self) -> str:
        return str(self.drone_id)

    def __repr__(self) -> str:
        return self.__str__()

    def go(self, update: str) -> None:
        """Updating the zone name when the drone moves on"""
        self.zone = update

    def go_to_connection_from_zone(self, update_connection: str) -> None:
        """Updating the connection name when the drone moves on"""
        self.connection = update_connection

    def go_to_zone(self, update_zone: str) -> None:
        """Updating the zone name and resets connection name to
        None when the drone moves on"""
        self.zone = update_zone
        self.connection = None

    # def move(self) -> None:


# class Rettangolo:
#     def __init__(self, coord: tuple[int, int] = (960, 540),
#                  screen_size: tuple[int, int] = (1920, 1080)):
#         self.x = coord[0]
#         self.y = coord[1]
#         self.screen_size = screen_size
#         self.speed_x = 0
#         self.speed_y = 0
#         self.rect = pygame.rect.Rect(0, 0, 50, 50)
#         self.rect.center = (self.x, self.y)

#     def set_speed(self, hor_speed: int, vert_speed: int):
#         self.speed_x = hor_speed
#         self.speed_y = vert_speed
#         self.rect.center = (self.x, self.y)

#     def move(self):
#         self.x += self.speed_x
#         self.y += self.speed_y
#         if self.x < 0:
#             self.x = self.screen_size[0]
#         if self.y < 0:
#             self.y = self.screen_size[1]
#         if self.x > self.screen_size[0]:
#             self.x = 0
#         if self.y > self.screen_size[1]:
#             self.y = 0
#         self.rect.center = (self.x, self.y)


# def main():
#     pygame.init()
#     display = pygame.display.set_mode((1920, 1080))
#     clock = pygame.time.Clock()
#     rettangolo = Rettangolo()
#     running = True
#     dt = 0

#     while running:
#         display.fill((230, 210, 220))
#         pygame.draw.rect(display, (150, 110, 130), rettangolo.rect)
#         rettangolo.move()
#         pygame.display.flip()
#         tempo_passato += dt
#         tempo_totale = 200
#         progresso = tempo_passato / tempo_totale
#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 running = False
#             if event.type == pygame.KEYDOWN:
#                 if event.key == pygame.K_q:
#                     running = False
#                 if event.key == pygame.K_UP:
#                     rettangolo.set_speed(0, -2)
#                 if event.key == pygame.K_DOWN:
#                     rettangolo.set_speed(0, 2)
#                 if event.key == pygame.K_RIGHT:
#                     rettangolo.set_speed(2, 0)
#                 if event.key == pygame.K_LEFT:
#                     rettangolo.set_speed(-2, 0)
#             if event.type == pygame.KEYUP:
#                 if event.key == pygame.K_UP:
#                     rettangolo.set_speed(0, 0)
#                 if event.key == pygame.K_DOWN:
#                     rettangolo.set_speed(0, 0)
#                 if event.key == pygame.K_RIGHT:
#                     rettangolo.set_speed(0, 0)
#                 if event.key == pygame.K_LEFT:
#                     rettangolo.set_speed(0, 0)
#         clock.tick(120)
#     pygame.quit()


# if __name__ == "__main__":
#     main()


class Fleet:
    """Hold all the drones and tell if they have all reached the end."""

    def __init__(self, start_zone: str, nb_drones: int,
                 end_zone: str) -> None:
        self.start_zone: str = start_zone
        self.nb_drones: int = nb_drones
        self.end_zone: str = end_zone
        self.drones: list[Drone] = []
        self.create_list_of_class_drones()
        print(f"number of drones :{self.drones}")

    def create_list_of_class_drones(self) -> None:
        """Create one Drone for each id, from 1 to nb_drones."""
        for drone_id in range(1, self.nb_drones + 1):
            self.drones.append(Drone(drone_id, self.start_zone))

    def check_if_end(self) -> bool:
        """Return True if every drone is in the end zone."""
        return all(d.zone == self.end_zone for d in self.drones)


class Zone:
    """Class that represents the zones"""

    def __init__(self, name: str,
                 x: int, y: int,
                 typezone: ZoneType,
                 color: str | None,
                 max_drones: int,
                 status: ZoneStatus
                 ) -> None:
        """Initialization of the variables used in this class"""
        self.name: str = name
        self.x: int = x
        self.y: int = y
        self.typezone = typezone
        self.color: str | None = color
        self.max_drones: int = max_drones
        self.status = status

    def __str__(self):
        return (self.name)

    def __repr__(self):
        return self.__str__()

    def has_priority(self) -> bool:
        """Return True if the zone has priority"""
        return self.typezone == ZoneType.PRIORITY

    def is_blocked(self) -> bool:
        """Return True if drones can never enter this zone."""
        return self.typezone == ZoneType.BLOCKED

    def move_cost(self) -> int:
        """Return how many turns a drone needs to enter this zone."""
        if self.is_blocked():
            raise ValueError(f"This is a {ZoneType.BLOCKED} zone")
        if self.typezone == ZoneType.RESTRICTED:
            return 2
        return 1

    def has_room(self, drones_inside: int) -> bool:
        """Return True if one more drone can be in the zone.
        Start and end zones have no limit."""
        if self.status != ZoneStatus.HUB:
            return True
        return drones_inside < self.max_drones

    def get_priority(self) -> int:
        """Return 0 if a zone is priority, else 1"""
        if self.typezone == ZoneType.PRIORITY:
            return 0
        return 1


class Connection:
    """Class that connects the zone without repetitions of zone's name"""

    def __init__(self, zone1: str,
                 zone2: str,
                 max_link_capacity: int,
                 name: str
                 ) -> None:
        """Initialization of the variables used in this class"""
        self.zone1: str = zone1
        self.max_link_capacity: int = max_link_capacity
        self.zone2: str = zone2
        self.name: str = name

    def __str__(self):
        return str(self.zone1)

    def __repr__(self):
        return self.__str__()

    def other_end(self, zone: str) -> str:
        """Return the zone at the opposite end of the connection."""
        if zone == self.zone1:
            return self.zone2
        if zone == self.zone2:
            return self.zone1
        raise ValueError(f"'{zone}' is not part of this connection")

    def has_room(self, drones_on_link: int) -> bool:
        """Return True if one more drone can use this connection."""
        return drones_on_link < self.max_link_capacity
