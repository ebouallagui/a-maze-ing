*This project has been created as part of the 42 curriculum by eboualla, tireis.*

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, generates a random (but reproducible) maze, writes it to an output file
in a hexadecimal wall format and displays it interactively in the terminal.

Every maze contains a visible "42" made of fully closed cells. Two modes are
available:

- **Perfect maze** (`PERFECT=True`): exactly one path between any two cells,
  so exactly one path from the entry to the exit. There are no loops.
- **Pac-Man board** (`PERFECT=False`): every corridor is reachable, the four
  corners and the centre are open corridors, there are many loops (so a
  chased player always has another way) and only very few dead ends.

The generation logic lives in a standalone, pip-installable package called
`mazegen` (see [Reusable package](#reusable-package)), so it can be reused in
later projects.

### Features

- Configurable size, entry, exit, output file and maze mode.
- Reproducible generation with an optional seed.
- Shortest path from entry to exit (breadth-first search).
- Interactive terminal display with ANSI colours.
- Re-generate, show/hide the solution, change wall and "42" colours.
- Animated maze generation (bonus).
- Clear error messages for every invalid input; the program never crashes
  with a traceback.

## Instructions

### Requirements

- Python 3.10 or newer
- A terminal that supports ANSI escape codes (macOS Terminal, iTerm,
  VS Code, most Linux terminals)

The program itself only uses the Python standard library. `flake8` and `mypy`
are needed for linting, `build` for building the package.

### Installation

```bash
git clone <repository-url> a-maze-ing
cd a-maze-ing
make install
```

`make install` installs the development tools (`flake8`, `mypy`) with pip.
Using a virtual environment is recommended. Create it **outside** the
project folder, otherwise `flake8 .` and `mypy .` also check the files inside
the virtual environment:

```bash
python3 -m venv ~/.venvs/amazing
source ~/.venvs/amazing/bin/activate
make install
```

### Execution

```bash
python3 a_maze_ing.py config.txt
```

or simply `make run`, which uses the default `config.txt`. Another file can be
passed with `make run CONFIG=other.txt`.

### Makefile rules

| Rule | Description |
|---|---|
| `make install` | Install `flake8` and `mypy` |
| `make run` | Run the program with `config.txt` |
| `make debug` | Run the program in the Python debugger (`pdb`) |
| `make clean` | Remove `__pycache__`, `.mypy_cache` and other caches |
| `make lint` | Run `flake8` and `mypy` with the flags required by the subject |
| `make lint-strict` | Run `flake8` and `mypy --strict` |

### Controls

After the maze has been generated, the program waits for a command
(type the letter and press Enter):

| Key | Action |
|---|---|
| `r` | Generate a new maze (animated if the animation is on) |
| `s` | Show / hide the shortest path from entry to exit |
| `c` | Change the wall colour (cycles through all colours) |
| `f` | Change the colour of the "42" pattern |
| `a` | Turn the generation animation on / off |
| `q` | Quit |

In the display, `O` is the entry, `X` the exit, `*` the solution path and `#`
the cells of the "42" pattern.

## Configuration file

The configuration file contains one `KEY=VALUE` pair per line.

- Lines starting with `#` and empty lines are ignored.
- Keys are case-insensitive; spaces around the key and the value are removed.
- A line is split at the first `=`.
- A key may only appear once.
- Unknown keys are ignored with a warning.

### Mandatory keys

| Key | Format | Description | Example |
|---|---|---|---|
| `WIDTH` | integer, 1 to 200 | Number of cells per row | `WIDTH=20` |
| `HEIGHT` | integer, 1 to 200 | Number of rows | `HEIGHT=15` |
| `ENTRY` | `x,y` | Entry cell, inside the maze | `ENTRY=0,0` |
| `EXIT` | `x,y` | Exit cell, inside the maze, different from the entry | `EXIT=19,14` |
| `OUTPUT_FILE` | file name | File the maze is written to | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True`/`False` (also `1`/`0`, `yes`/`no`) | Perfect maze or Pac-Man board | `PERFECT=True` |

### Optional keys

| Key | Format | Default | Description |
|---|---|---|---|
| `SEED` | integer | random | Same seed and same settings always give the same maze |
| `WALL_COLOR` | `white`, `red`, `green`, `blue`, `yellow` | `white` | Wall colour at start |

Coordinates start at `(0,0)` in the top-left corner. `x` grows to the right,
`y` grows downwards.

### Example (default `config.txt`)

```ini
# A-Maze-ing default configuration
WIDTH=15
HEIGHT=15
ENTRY=2,4
EXIT=12,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
WALL_COLOR=white
```

### Error handling

A missing file, a line without `=`, a duplicate or missing key, a value that
is not a number, a size out of range, an entry or exit outside the maze, the
same cell for entry and exit and an unwritable output file all produce a clear
error message and exit status 1.

If the maze is smaller than 9x7 cells, or the entry or exit lies on the
"42" pattern, the pattern is omitted and an error message is printed.

## Output file format

Each cell is written as one hexadecimal digit. Each bit is a wall
(1 = closed, 0 = open):

| Bit | Value | Wall |
|---|---|---|
| 0 (LSB) | 1 | North |
| 1 | 2 | East |
| 2 | 4 | South |
| 3 | 8 | West |

Example: `3` (`0011`) has its north and east walls closed, `A` (`1010`) its
east and west walls, `F` all four walls (used for the "42" cells).

The file contains one row per line, then an empty line, then the entry
coordinates, the exit coordinates and the shortest path as letters
`N`, `E`, `S`, `W`. Every line ends with `\n`.

```text
953953...
...

2,4
12,14
SSEEN...
```

## Maze generation algorithm

### Recursive backtracker (depth-first search)

1. Every cell starts with all four walls closed.
2. The cells of the "42" pattern are marked as visited before starting, so
   the algorithm never enters them and they stay fully closed.
3. The algorithm starts at the entry and pushes it onto a stack.
4. While the stack is not empty, it looks at the cell on top of the stack:
   - if it has unvisited neighbours, one of them is chosen at random, the
     wall between the two cells is removed (on both sides, so the data stays
     coherent) and the neighbour is pushed onto the stack;
   - otherwise the cell is popped (backtracking).
5. When the stack is empty, every reachable cell has been visited exactly
   once. The result is a spanning tree: fully connected and without loops,
   i.e. a perfect maze.

The algorithm is implemented with an explicit stack instead of recursion, so
large mazes do not hit Python's recursion limit.

### Pac-Man mode (`PERFECT=False`)

After the perfect maze has been built, every dead end gets one extra opening
("braiding"). A wall is only removed if:

- it is not an outer wall,
- neither cell belongs to the "42" pattern,
- no fully open 3x3 area would appear (corridors are never wider than 2).

This creates many loops and leaves only a couple of dead ends, usually next
to the "42" pattern, where no wall can be removed safely.

The "42" is placed so that the centre of the maze always falls into the gap
between the "4" and the "2", so the centre stays an open corridor. A margin
of one cell to the border makes sure no cell can be enclosed.

### Solving: breadth-first search

The shortest path is found with a breadth-first search (BFS) from the entry.
BFS visits the cells in order of their distance, so the first time it reaches
the exit, it has found a shortest path. For every cell it stores where it came
from; the path is then followed backwards from the exit and reversed.

### Why these algorithms?

- The recursive backtracker is easy to understand and to explain, it
  guarantees a perfect, fully connected maze and it produces long, winding
  corridors, which makes the mazes interesting.
- Its result is a spanning tree, which is exactly what the perfect mode
  needs. Loops for the Pac-Man mode are then added in a controlled way.
- It runs in linear time (each cell is pushed and popped once) and is fully
  reproducible with a seeded `random.Random`.
- BFS is the simplest algorithm that guarantees a shortest path when all
  steps have the same cost; Dijkstra or A* are not needed here.

## Reusable package

The reusable part of the project is the `mazegen` package
(`mazegen/generator.py`), which contains the `MazeGenerator` class. It does
not depend on the configuration parser or on the terminal display.

The built package is at the root of the repository:
`mazegen-1.0.0-py3-none-any.whl`.

### Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Basic example

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=True,   # False for a Pac-Man board with loops
    seed=42,        # None for a different maze every time
)
generator.generate()

grid = generator.grid          # grid[y][x], wall bits N=1, E=2, S=4, W=8
path = generator.solve()       # e.g. "SSEEN..."
pattern = generator.cells_42   # set of (x, y) cells of the "42"
```

- **Custom parameters**: size, entry, exit, mode and seed are passed to the
  constructor. Invalid values raise `ValueError`.
- **Maze structure**: `generator.grid` is a list of rows; each cell is an
  integer whose bits are the closed walls.
- **Solution**: `generator.solve()` returns the shortest path as a string of
  `N`, `E`, `S`, `W`.
- **New maze**: calling `generate()` again builds a new maze with the next
  random values.
- **Animation hook**: `generate(on_step=callback)` calls `callback()` after
  every removed wall.

More details are in [`mazegen/README.md`](mazegen/README.md).

### Building the package from source

```bash
python3 -m venv ~/.venvs/amazing-build
source ~/.venvs/amazing-build/bin/activate
pip install build
python -m build
cp dist/mazegen-1.0.0-py3-none-any.whl .
```

`python -m build` reads `pyproject.toml` and creates a `.whl` and a `.tar.gz`
in `dist/`. Only the `mazegen/` folder is included in the package.

## Advanced features

- **Generation animation** (bonus): the maze is drawn after every removed
  wall, both at start and when pressing `r`. The cursor jumps back to the
  top-left corner instead of clearing the screen, so the terminal does not
  flicker. The speed adapts to the maze size (about 4 seconds in total). If
  the terminal window is too small for the whole maze, the maze is generated
  without animation and a message is shown. The animation can be turned off
  with `a`.
- **"42" colour**: the "42" pattern has its own colour, which can be changed
  with `f`.

## Project structure

```text
.
├── a_maze_ing.py                    # main program
├── config.py                        # configuration file parser
├── maze_visualizer.py               # terminal display and controls
├── mazegen/                         # reusable package
│   ├── __init__.py
│   ├── generator.py                 # MazeGenerator class
│   └── README.md
├── mazegen-1.0.0-py3-none-any.whl   # built package
├── config.txt                       # default configuration
├── pyproject.toml                   # package build configuration
├── Makefile
├── README.md
├── LICENSE.md
└── .gitignore
```

## Team and project management

### Team roles

| Team member | Role | Responsibilities |
|---|---|---|
| tireis | Generation and core logic | Maze generator (backtracker, "42" pattern, 3x3 check, dead-end removal, BFS solver), configuration parser, main program, animation hook in the generator |
| eboualla | Display and project setup | Terminal visualizer (drawing, colours, controls, solution path, animation display), Makefile, `.gitignore`, documentation, license, package build |

### Planning

**Initial plan:**

1. Read the subject and agree on the data structure (wall bits per cell).
2. Implement the generator and the configuration parser.
3. Implement the terminal display in parallel.
4. Connect everything in `a_maze_ing.py` and write the output file.
5. Test, lint, write the documentation and build the package.

**How it evolved:**

The generator and the visualizer were developed in parallel on the first
day, so integration happened on the second day. Testing against the subject
then showed several problems that took more time than planned: the program
crashed when starting the display, the wall colour from the configuration
was ignored, re-generating was missing, and in Pac-Man mode the centre of
the maze was inside the "42" pattern. Fixing these, adding the animation
bonus and building the package took most of the second day.

### What worked well

- Splitting the work into generator and display, connected only through the
  `grid` structure, let us work in parallel without many conflicts.
- Checking every change with `flake8` and `mypy`.
- Writing a small checker script (wall coherence, connectivity, 3x3 areas,
  loops, dead ends) that tested many maze sizes at once.

### What could be improved

- Agree earlier on the interface between the modules, to avoid integration
  bugs at the end.
- Write automated tests from the beginning instead of testing by hand.
- Use clearer commit messages.

### Tools used

- Python 3, with `random`, `collections.deque`, `dataclasses`, `typing`
- Git
- flake8, mypy, pdb
- venv, `build` (Python packaging)
- VS Code
- AI assistants (see below)

## Resources

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Jamis Buck: Maze Generation: Recursive Backtracking](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking)
- [Think Labyrinth: Maze Algorithms](https://www.astrolog.org/labyrnth/algrithm.htm)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)
- [ANSI escape code (Wikipedia)](https://en.wikipedia.org/wiki/ANSI_escape_code)
- [Python documentation](https://docs.python.org/3/): `random`, `collections.deque`, `shutil.get_terminal_size`
- [PEP 257: Docstring Conventions](https://peps.python.org/pep-0257/)
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Choose a License](https://choosealicense.com/licenses/mit/)

### AI usage

AI assistants (ChatGPT and Claude) were used for:

- understanding the subject and Python concepts (type hints, mypy, packaging);
- reviewing the project against the subject and finding bugs (crash at
  start, wall colour from the config ignored, "42" covering the centre in
  Pac-Man mode, missing re-generate command);
- improving the animation (no flickering, speed adapted to the maze size,
  fallback when the terminal is too small);
- drafting the documentation (both READMEs) and the `.gitignore`;
- explaining how to build and test the `mazegen` package.

All AI suggestions were reviewed, tested and adapted by the team. We can
explain every part of the code.

## License

This project is distributed under the MIT License. See
[LICENSE.md](LICENSE.md).
