*This project has been created as part of the 42 curriculum by cavivian.*

# Fly-in

## Description

**Fly-in** routes a fleet of drones from a start zone to an end zone through
a network of connected zones, in the fewest possible simulation turns.

The map is read from a text file. Every zone has a type (normal, priority,
restricted or blocked), an optional color and a capacity. Every connection
has a capacity too. The program plans the moves of all the drones, prints the
result turn by turn, and shows the simulation in a graphical window.

Main features:

- a **parser** that checks the whole file and stops with the line number and
  the cause of any error;
- a **graph** (adjacency list) of the zones, without the blocked ones, and a
  Dijkstra search with the turn cost of every zone;
- a **planner** that moves all the drones together without ever exceeding the
  capacity of a zone or of a connection, and without deadlocks;
- an **output** in the format required by the subject, one line per turn;
- a **pygame window** that shows the map and the drones, turn by turn.

Constraints respected: Python 3.10+, flake8 and mypy, no graph library, object
oriented code, type hints and docstrings everywhere.

## Instructions

### Requirements

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/) to install the dependencies (`pygame`,
  `flake8`, `mypy`)

### Install

```
make install
```

### Run

```
make run
```

`make run` launches the project on a default map. To choose the map:

```
uv run python3 __main__.py maps/easy/02_simple_fork.txt
```

A window opens with the map and the drones at the start zone.

- **Right arrow**: plays one turn. The drones move in the window and the line
  of that turn is printed on the terminal.
- **Close the window**: ends the program.

### Other commands

| Command | What it does |
|---|---|
| `make debug` | runs the program with the Python debugger (`pdb`) |
| `make lint` | runs `flake8` and `mypy` |
| `make lint-strict` | runs `flake8` and `mypy --strict` |
| `make clean` | removes `__pycache__` and `.mypy_cache` |

### Map format

```
nb_drones: 4

start_hub: start 0 0 [color=green]
hub: junction 1 0 [color=yellow max_drones=2]
end_hub: goal 3 0 [color=red]

connection: start-junction [max_link_capacity=2]
```

- `nb_drones: <n>` must come first. Comments start with `#`.
- Zones: `hub: <name> <x> <y> [zone=<type> color=<color> max_drones=<n>]`
  (also `start_hub:` and `end_hub:`). Zone types: `normal` (default),
  `priority`, `restricted`, `blocked`.
- Connections: `connection: <zone1>-<zone2> [max_link_capacity=<n>]`.
  Connections work in both directions.
- Defaults: `zone=normal`, `max_drones=1`, `max_link_capacity=1`. The
  `max_drones` value is ignored on the start and end zones.

### Example

Input (`maps/easy/02_simple_fork.txt`, 4 drones):

```
start_hub: start 0 0 [color=green]
hub: junction 1 0 [color=yellow max_drones=2]
hub: path_a 2 1 [color=blue]
hub: path_b 2 -1 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-junction [max_link_capacity=2]
connection: junction-path_a
connection: junction-path_b
connection: path_a-goal
connection: path_b-goal
```

Output (4 turns):

```
D1-junction D2-junction
D1-path_a D2-path_b D3-junction D4-junction
D1-goal D2-goal D3-path_a D4-path_b
D3-goal D4-goal
```

How to read it:

- one line is one turn, and only the drones that move are written;
- `D<id>-<zone>`: the drone arrives in that zone at the end of the turn;
- `D<id>-<connection>`: the drone is in flight on a connection towards a
  *restricted* zone (these zones need 2 turns: the drone enters the
  connection in one turn and **must** arrive in the next one);
- drones that reached the end zone are not tracked any more.

In turn 1 only two drones enter `junction` because its capacity is 2. In turn
2 the first two drones leave it, so the other two can enter in the same turn.

### Error handling

The program never ends with a traceback. It prints a message and exits:

| Situation | Message |
|---|---|
| wrong number of arguments | `I only need 1 argument` |
| missing file, directory, no permission | `Error: file '...' not found`, `Error: cannot read ...` |
| invalid line in the map | `Error: line <n>: <cause>` |
| no `end_hub`, duplicated names, unknown zone in a connection, ... | `Error: <cause>` |
| end zone blocked or not reachable | `Error: END_HUB is blocked` or `Error: no route found for the drones` |

## Algorithm and implementation strategy

### 1. Parsing (`parse.py`)

The file is read line by line. Each line is checked with a regular expression
(`re.fullmatch`) with named groups, one expression for `nb_drones`, one for
the zones and one for the connections. The options in brackets are split into
key/value pairs, the missing ones get their default value, and the values are
converted and checked (types, positive capacities, duplicated tags).
Rules checked while reading (so that the error has a line number): `nb_drones`
before everything else, duplicated zone names, connections only between zones
already defined, a connection that links a zone to itself, duplicated
connections (`a-b` and `b-a` are the same). Rules checked at the end: exactly
one start and one end zone. Any error is raised as `ParseError(line, cause)`.

### 2. Classes (`classes.py`)

`ZoneType` and `ZoneStatus` are enums. `Zone` and `Connection` hold the data
read from the map and answer simple questions (`is_blocked`, `move_cost`,
`has_room`, `other_end`). `Drone` knows only its own zone and, when it is in
flight, the connection it is on. `Fleet` creates the drones.

### 3. Graph and Dijkstra (`algorithm.py`)

`Graph` builds the **adjacency list**: for every zone, the list of its
connections. A connection that touches a blocked zone is left out, so a
blocked zone can never be entered or crossed. The cost of a step is the cost
of the **destination** zone: 1 turn for normal and priority zones, 2 for
restricted zones. Dijkstra (with `heapq`) computes the cheapest cost for a
single drone, with a tie-break that prefers priority zones. This is also the
lower bound of the total turns, and it detects a blocked end zone early.

### 4. The planner (`simulation.py`)

Moving the drones one turn at a time and solving the conflicts afterwards
needs a lot of special cases (deadlocks, drones that swap places, rerouting).
For this reason the drones are planned **one after the other on a booking
calendar**:

- two tables record how many drones are in each zone at the end of each turn,
  and how many drones use each connection in each turn;
- a drone is planned with a search similar to Dijkstra, but a state is
  `(zone, turn)`. From each state it can **wait**, **move** to a neighbour
  (1 turn) or **move to a restricted zone** (2 turns);
- a move is allowed only if the calendar says that the connection and the
  destination zone have room *at that turn*. For a restricted zone both turns
  of the flight are checked on the connection, and the room in the destination
  zone is checked at the arrival turn, because a drone in flight cannot wait;
- the search ends at the first turn in which the end zone is reached. Among the
  routes with the same arrival turn it prefers the one with more priority
  zones. A limit on the number of turns stops the search if there is no route;
- once the route is found, the drone **books** its zones and connections, and
  the next drone is planned on what is still free.

Because every drone enters a zone only when the calendar guarantees the room
for as long as it stays there, a capacity is never exceeded and the drones can
never block each other. A drone that leaves a zone frees its place in the same
turn, as the subject requires. The start and end zones have no limit.

### 5. Output and complexity

The moves booked by each drone are grouped by turn, and the drones of a line
are written in order of id. With `Z` zones, `D` drones and a turn limit
`T = 4 (Z + D) + 10`, planning one drone visits at most `Z * T` states, so the
whole planning costs about `O(D * Z * T * deg * log(Z * T))`, where `deg` is
the number of connections of a zone. Each drone is planned only once (nothing
is recalculated): the calendar is the only data kept between drones, and it
uses `O(D * route length)` memory.

### 6. Results

Turns obtained on the maps of the subject, with the reference targets:

| Map | Drones | Turns | Target |
|---|---|---|---|
| easy / linear path | 2 | 4 | 6 |
| easy / simple fork | 4 | 4 | 8 |
| easy / basic capacity | 4 | 4 | 6 |
| medium / dead end trap | 5 | 8 | 12 |
| medium / circular loop | 6 | 15 | 15 |
| medium / priority puzzle | 5 | 7 | 12 |
| hard / maze nightmare | 8 | 14 | 30 |
| hard / capacity hell | 12 | 16 | 35 |
| hard / ultimate challenge | 15 | 26 | 45 |
| challenger / the impossible dream | 25 | 43 | 45 (record) |

### 7. Limits

- The drones are planned in order of id: the first one gets the best route.
  The result is valid but not guaranteed to be the minimum possible.
- In the output, the name of a connection is written as in the map file
  (`zone1-zone2`).

## Visual representation

The window is drawn with `pygame` and is resizable.

- The coordinates of the zones are placed on a grid (a matrix built from the
  minimum and maximum `x` and `y`), and the size of a cell adapts to the size
  of the window, so every map fits.
- Every zone is a circle with its name. The circle uses the `color` written in
  the map file. A zone without color, or with a color that pygame does not
  know, is gray.
- Connections are drawn as lines between the zones.
- Drones are black triangles. At every press of the right arrow, the drones
  are placed where they are at the end of the next turn, and the line of that
  turn is printed on the terminal.

It makes the capacity rules easy to follow: for example, on the simple fork
you can see two drones entering `junction` first, and the other two waiting at
the start.

Known limits: several drones in the same zone are drawn on top of each other,
and a drone in flight towards a restricted zone is drawn in the zone it left.

## Project structure

| File | Content |
|---|---|
| `__main__.py` | entry point: reads the map, runs the simulation, opens the window |
| `parse.py` | parser and its error class `ParseError` |
| `classes.py` | `ZoneType`, `ZoneStatus`, `Drone`, `Fleet`, `Zone`, `Connection` |
| `algorithm.py` | `Graph`: adjacency list and Dijkstra |
| `simulation.py` | `Simulation`: booking calendar, planner, output lines |
| `visual.py` | `Visual` and `Maps`: pygame window |
| `maps/` | maps of the subject |

## Resources

References:

- [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- D. Silver, *Cooperative Pathfinding* (AIIDE 2005): reservation tables and
  search in space and time, the idea behind the planner
- [Python documentation](https://docs.python.org/3/): `heapq`, `re`, `enum`,
  `typing`
- [pygame documentation](https://www.pygame.org/docs/)
- [mypy documentation](https://mypy.readthedocs.io/) and
  [flake8 documentation](https://flake8.pycqa.org/)

### Use of AI

AI (Claude, by Anthropic) was used as a tutor and reviewer during the whole
project:

- to explain concepts (regular expressions, classes and enums, dictionaries,
  Dijkstra's algorithm, type hints and mypy, pygame);
- to review the code and to understand error messages (tracebacks, mypy and
  flake8 output);
- to compare design alternatives for the routing of the fleet (a reactive
  conflict solver and the booking calendar);
- to write a first version of the booking planner in `simulation.py`, which
  was then integrated and modified in the project, and a separate script used
  to check the output against the rules of the subject;
- to draft this README.

The parser, the classes, the graph, the visual part and the integration of the
planner were written by the author with this help. The author reviewed,
tested and can explain every file of the project.
