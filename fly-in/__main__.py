import sys
from parse import Parsing, ParseError
from classes import ZoneStatus, Fleet
from algorithm import Graph
from visual import Visual
from simulation import Simulation


class Main:
    """Main part of the project, it calls every class of he project"""
    def main(self) -> None:
        if len(sys.argv) != 2:
            raise SystemExit("I only need 1 argument")
        try:
            io = Parsing(sys.argv[1])
            io.open()
            # assert io.nb_drones is not None
            start = next(z.name for z in io.zone
                         if z.status == ZoneStatus.START_HUB)
            end = next(z.name for z in io.zone
                       if z.status == ZoneStatus.END_HUB)
            fleet = Fleet(start, io.nb_drones, end)
            graph = Graph(io.zone, io.connections, start, end)
            simulation = Simulation(io.nb_drones, graph)
            simulation.run()
            visual = Visual(io.zone, fleet.drones, io.connections, simulation)
            visual.body()
            print(visual.turn)
        except FileNotFoundError:
            raise SystemExit(f"Error: file '{sys.argv[1]}' not found")
        except OSError as e:
            raise SystemExit(f"Error: cannot read "
                             f"'{sys.argv[1]}': {e.strerror}")
        except (ParseError, ValueError) as e:
            raise SystemExit(f"Error: {e}")


if __name__ == "__main__":
    main = Main()
    main.main()
