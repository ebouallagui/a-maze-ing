*This module has been created as part of the 42 curriculum by eboualla, tireis.*

# mazegen

A reusable Python maze generator, developed as part of the 42 A-Maze-ing
project. It has no dependencies outside the Python standard library and no
link to any display or configuration format, so it can be used in other
projects.

## Requirements

- Python 3.10 or newer

## Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Quick start

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=10,
    height=8,
    entry=(0, 0),
    exit=(9, 7),
    perfect=True,
    seed=42,
)
generator.generate()

print(generator.grid)     # the maze structure
print(generator.solve())  # the shortest path, e.g. "SESSE..."
```

## Parameters

All parameters are passed to the constructor:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `width` | `int` | | Number of cells per row (must be positive) |
| `height` | `int` | | Number of rows (must be positive) |
| `entry` | `tuple[int, int]` | | Entry cell `(x, y)`, inside the maze |
| `exit` | `tuple[int, int]` | | Exit cell `(x, y)`, inside the maze, different from the entry |
| `perfect` | `bool` | `False` | `True`: perfect maze (exactly one path between two cells). `False`: maze with loops and very few dead ends |
| `seed` | `int \| None` | `None` | Seed for the random generator. The same seed and parameters always give the same maze. `None` gives a different maze every time |

Invalid parameters (size not positive, entry or exit outside the maze, entry
equal to exit) raise a `ValueError`.

Coordinates start at `(0, 0)` in the top-left corner; `x` grows to the right,
`y` grows downwards.

## Generating

```python
generator.generate()
```

builds the maze. Calling `generate()` again builds a new maze, using the next
random values of the same generator (still reproducible with a seed).

`generate()` accepts an optional callback, called with no arguments after
every removed wall. It can read the current state from `generator.grid`, for
example to animate the generation:

```python
def draw() -> None:
    print(generator.grid)

generator.generate(on_step=draw)
```

## Accessing the maze structure

```python
grid = generator.grid
cell = grid[y][x]
```

`grid` is a list of `height` rows, each a list of `width` integers. Each
integer stores the closed walls of one cell as bits:

| Constant | Value | Wall |
|---|---|---|
| `MazeGenerator.NORTH` | 1 | North |
| `MazeGenerator.EAST` | 2 | East |
| `MazeGenerator.SOUTH` | 4 | South |
| `MazeGenerator.WEST` | 8 | West |

A set bit means the wall is closed:

```python
if grid[y][x] & MazeGenerator.EAST:
    print("wall on the east side")
```

Neighbouring cells always agree on their shared wall, and the outer border is
always closed.

Other attributes:

- `generator.cells_42`: set of `(x, y)` cells that form the "42" pattern.
  These cells are fully closed (value 15). The set is empty if the pattern was
  omitted: if the maze is smaller than 9x7, or the entry or exit lies on the
  pattern. In that case an error message is printed on stderr.
- `generator.width`, `generator.height`, `generator.entry`,
  `generator.exit`, `generator.perfect`: the parameters.

## Getting a solution

```python
path = generator.solve()
```

returns the shortest path from the entry to the exit as a string of the
letters `N`, `E`, `S`, `W`, one letter per step. It uses a breadth-first
search. If no path exists, it returns an empty string.

## Complete example

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=False,
    seed=7,
)
generator.generate()

for row in generator.grid:
    print("".join(f"{cell:X}" for cell in row))

print("Path:", generator.solve())
print("42 cells:", len(generator.cells_42))
```

## Algorithms

- **Generation**: recursive backtracker (depth-first search with an explicit
  stack), starting at the entry. The "42" cells are marked as visited first,
  so they stay closed. In non-perfect mode, an extra wall is then removed at
  each dead end, as long as no 3x3 open area appears and the "42" stays
  closed.
- **Solving**: breadth-first search, which always finds a shortest path.

## Building from source

From the root of the repository:

```bash
pip install build
python -m build
```

The `.whl` and `.tar.gz` files are created in `dist/`.

## License

MIT License. See `LICENSE.md` at the root of the repository.
