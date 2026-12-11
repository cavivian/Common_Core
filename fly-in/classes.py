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
        self.path_index: int = 0
        self.started: bool = False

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

    def advance_path(self) -> None:
        self.path_index += 1


class Fleet:
    """Handle all the drones and tell if they have all reached the end."""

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


class Simulation:
    def __init__(self, drones: list[Drone],
                 path: list[str],
                 connections: list[Connection],
                 fleet: Fleet,
                 zones_by_name: str) -> None:
        self.drones: list[Drone] = drones
        self.path: list[str] = path
        self.connections: list[Connection] = connections
        self.history: list[list[str]] = []
        self.fleet: Fleet = fleet
        self.zones_by_name: dict[str, Zone] = zones_by_name
        self.paths: dict[int, list[str]] = {}
        for drone in self.drones:
            self.paths[drone.drone_id] = self.path.copy()
        print(f"sto stampando i path per ogni drone: {self.paths}")

    def run(self) -> bool:
        turn: list[str] = []
        for drone in self.drones:
            if drone.path_index == len(self.paths[drone.drone_id]) - 1:
                continue
            tmp = self.zones_by_name[self.paths[drone.drone_id]
                                     [drone.path_index + 1]]
            next_zone = tmp
            if drone.connection is not None:
                drone.go_to_zone(next_zone.name)
                turn.append(f"D{drone.drone_id}-{drone.zone}")
                drone.advance_path()
                continue
            if next_zone.typezone == ZoneType.RESTRICTED:
                for connection in self.connections:
                    if connection.other_end(drone.zone) == next_zone.name:
                        drone.go_to_connection_from_zone(connection.name)
                        drone.started = True
                        turn.append(f"D{drone.drone_id}-"
                                    f"{connection.name}")
                        break
                continue
            drone.go(self.paths[drone.drone_id][drone.path_index + 1])
            print(drone.zone)
            turn.append(f"D{drone.drone_id}-{drone.zone}")
            drone.advance_path()
        self.history.append(turn)
        if not turn:
            pass
        return self.fleet.check_if_end()
