import pygame
from classes import Zone, Drone, Connection
from simulation import Simulation

WIDTH, HEIGHT = 800, 600


class Visual:
    """Graphical representation using pygame"""

    def __init__(self, zones: list[Zone], drones: list[Drone],
                 connection: list[Connection],
                 simulation: Simulation) -> None:
        """Variable declarations"""
        self.zones: list[Zone] = zones
        self.drones: list[Drone] = drones
        self.connections: list[Connection] = connection
        self.running: bool = True
        self.delta_time: float = 0.0
        self.maps = Maps(self.zones)
        self.cell_height: float = 0
        self.cell_width: float = 0
        self.cell_size: float = 0
        self.zone_positions: dict[str, tuple[float, float]] = {}
        self.radius: float = 35
        self.simulation: Simulation = simulation
        self.turn: int = 0

    def body(self) -> None:
        """Main part of this class. Its chores are:
            - initialize the zone's name font
            - create the pygame window
            - calculate the cell size and its center
            - call take_clock() method
            - run the display"""
        pygame.init()
        self.font = pygame.font.Font(None, 15)
        screen: pygame.surface.Surface = pygame.display.set_mode(
            (WIDTH, HEIGHT), pygame.RESIZABLE)
        self.take_clock()
        while self.running:
            larghezza, altezza = screen.get_size()
            self.calculate_cell_size(larghezza, altezza)
            self.calculate_cell_center()
            self.display(screen)
        pygame.quit()

    def take_clock(self) -> None:
        """Method of the clock"""
        self.clock = pygame.time.Clock()

    def display(self, screen: pygame.surface.Surface) -> None:
        """Method of the screen"""
        screen.fill((255, 182, 193))
        pygame.display.set_caption("Fly-in")
        self.draw_the_circle(screen)
        self.draw_the_drone(screen)
        pygame.display.flip()
        self.events()
        self.clock.tick(60)

    def events(self) -> None:
        """This method shows what pygame has to do"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    if self.turn < self.simulation.total_turns:
                        self.simulation.apply_turn(self.drones, self.turn + 1)
                        self.turn += 1
                        self.simulation.count(self.turn)
                        self.simulation.output_lines(self.turn)

    def calculate_cell_size(self, larghezza: float, altezza: float) -> None:
        """This method calculates the height and the  width of the cells"""
        self.cell_height = altezza / len(self.maps.matrix)
        self.cell_width = larghezza / len(self.maps.matrix[0])
        self.cell_size = min(self.cell_height, self.cell_width)

    def calculate_cell_center(self) -> None:
        """This method calculates the center of the cell to put
        inside the circle of the zone and its name"""
        for z in self.maps.zone:
            column: int = z.x - self.maps.min_x
            row: int = self.maps.max_y - z.y
            center_x: float = (column * self.cell_size) + (self.cell_size / 2)
            center_y: float = (row * self.cell_size) + (self.cell_size / 2)
            self.zone_positions[z.name] = center_x, center_y

    def draw_the_circle(self, screen: pygame.surface.Surface) -> None:
        """That method draws the circle. Every circle represents
        a zone of the map. In the first cyclethe lines of the connections
        are drawn, while in the second the zones and names"""
        for z in self.zones:
            coord = self.zone_positions[z.name]
            color = self.get_color(z)
            for lines in self.draw_connections(z):
                pygame.draw.line(screen, (255, 255, 255), coord, lines)
        for z in self.zones:
            coord = self.zone_positions[z.name]
            color = self.get_color(z)
            text = self.font.render(z.name, True, (0, 0, 0))
            pygame.draw.circle(screen, color, coord, self.radius)
            larghezza, altezza = text.get_size()
            text_x = coord[0] - larghezza / 2
            text_y = coord[1] - altezza / 2
            screen.blit(text, (text_x, text_y))

    def get_color(self, z: Zone) -> pygame.Color:
        """This method gives the color"""
        gray = pygame.Color(128, 128, 128)
        if z.color is None:
            return gray
        try:
            return pygame.Color(z.color)
        except ValueError:
            return gray

    def draw_connections(self, z: Zone
                         ) -> list[tuple[float, float]]:
        """This method returns the coordinates of the area opposite to
        the recurring one"""
        conn_list: list[tuple[float, float]] = []
        for c in self.connections:
            if z.name == c.zone1 or z.name == c.zone2:
                other_zone = c.other_end(z.name)
                con_pos = self.zone_positions[other_zone]
                conn_list.append(con_pos)
        return conn_list

    def draw_the_drone(self, screen: pygame.surface.Surface) -> None:
        """This method draws the drones"""
        for drone in self.drones:
            coord = self.zone_positions[drone.zone]
            x, y = coord
            top = (x, y - 15)
            inf_sx = (x - 15, y + 15)
            inf_dx = (x + 15, y + 15)
            pygame.draw.polygon(screen, drone.color,
                                (coord, top, inf_sx, inf_dx))


class Maps:
    """This class creates the map matrix. In fact,
    it only serves as the basis for creating the graphs of
    the zones and connections: each cell in the matrix
    represents a zone based on the given coordinates"""

    def __init__(self, zone: list[Zone]) -> None:
        """Inizialization variables"""
        self.zone: list[Zone] = zone
        self.y: list[int] = [z.y for z in self.zone]
        self.x: list[int] = [z.x for z in self.zone]
        self.min_y: int = min(self.y)
        self.min_x: int = min(self.x)
        self.max_y: int = max(self.y)
        self.max_x: int = max(self.x)
        self.matrix = self.build_matrix()
        self.zones_in_matrix()

    def build_matrix(self) -> list[list[Zone | str]]:
        """This method creates the matrix that will be used """
        temp: list[list[Zone | str]] = []
        for j in range(self.min_y, self.max_y + 1):
            riga: list[Zone | str] = []
            for i in range(self.min_x, self.max_x + 1):
                riga.append('.')
            temp.append(riga)
        self.matrix = temp
        return self.matrix

    def zones_in_matrix(self) -> None:
        """Put each zone in the matrix cell given by its coordinates."""
        for z in self.zone:
            column: int = z.x - self.min_x
            row: int = self.max_y - z.y
            self.matrix[row][column] = z
