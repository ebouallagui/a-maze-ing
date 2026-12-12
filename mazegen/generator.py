"""Maze generation module.

Provides the MazeGenerator class, which builds a maze on a rectangular
grid, optionally embeds a "42" pattern of fully closed cells and can
compute the shortest path from the entry to the exit.
"""

import random
import sys
from collections import deque
from typing import Optional, Callable


class MazeGenerator:
    """Generate a maze on a rectangular grid.

    The maze is built with a recursive backtracker (depth-first search).
    In perfect mode the result has exactly one path between any two
    cells. Otherwise extra walls are removed at dead ends, which creates
    loops and leaves only a few dead ends.

    Attributes:
        width: Number of cells per row.
        height: Number of rows.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        perfect: True for a perfect maze, False for a maze with loops.
        rng: Random number generator, seeded for reproducibility.
        grid: grid[y][x] holds the wall bits (N=1, E=2, S=4, W=8).
            A set bit means the wall is closed.
        cells_42: Cells that form the "42" pattern. They stay fully
            closed.
    """

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8
    ALL_WALLS = NORTH | EAST | SOUTH | WEST

    DIRECTIONS: dict[str, tuple[int, int, int]] = {
        "N": (0, -1, NORTH),
        "E": (1, 0, EAST),
        "S": (0, 1, SOUTH),
        "W": (-1, 0, WEST),
    }

    PATTERN_42 = [
        "#.#.###",
        "#.#...#",
        "###.###",
        "..#.#..",
        "..#.###",
    ]

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = False,
        seed: Optional[int] = None,
    ) -> None:
        """Create a maze generator.

        The maze itself is not built here; call generate() for that.

        Args:
            width: Number of cells per row. Must be positive.
            height: Number of rows. Must be positive.
            entry: Entry cell as (x, y). Must lie inside the grid.
            exit: Exit cell as (x, y). Must lie inside the grid and
                differ from the entry.
            perfect: If True, build a perfect maze (no loops).
                If False, build a maze with loops and few dead ends.
            seed: Seed for the random number generator. The same seed
                always produces the same maze. None picks a random one.

        Raises:
            ValueError: If the size is not positive, entry or exit lie
                outside the grid, or entry and exit are the same cell.
        """
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive")
        if not self._in_bounds(entry, width, height):
            raise ValueError(f"Entry {entry} is outside the maze")
        if not self._in_bounds(exit, width, height):
            raise ValueError(f"Exit {exit} is outside the maze")
        if entry == exit:
            raise ValueError(
                f"Entry {entry} and Exit {exit} cannot be the same"
            )
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.rng = random.Random(seed)
        self.grid: list[list[int]] = []
        self.cells_42: set[tuple[int, int]] = set()

    @staticmethod
    def _in_bounds(cell: tuple[int, int], width: int, height: int) -> bool:
        """Check whether a cell lies inside a grid of the given size.

        Args:
            cell: Cell as (x, y).
            width: Grid width.
            height: Grid height.

        Returns:
            True if the cell lies inside the grid, False otherwise.
        """
        x, y = cell
        return 0 <= x < width and 0 <= y < height

    def _init_grid(self) -> None:
        """Initialize the grid with every wall of every cell closed."""
        self.grid = [
            [self.ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def _neighbors(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return the neighbouring cells of (x, y) that lie in the grid.

        Args:
            x: x coordinate of the cell.
            y: y coordinate of the cell.

        Returns:
            List of neighbouring cells as (x, y) tuples.
        """
        result: list[tuple[int, int]] = []
        for dx, dy in [(0, 1), (1, 0), (-1, 0), (0, -1)]:
            nx = x + dx
            ny = y + dy
            if self.width > nx >= 0 and self.height > ny >= 0:
                result.append((nx, ny))
        return result

    def _remove_wall(self, a: tuple[int, int], b: tuple[int, int]) -> None:
        """Remove the wall between two adjacent cells on both sides.

        Args:
            a: First cell as (x, y).
            b: Neighbouring cell as (x, y).

        Raises:
            ValueError: If the cells are not adjacent.
        """
        ax, ay = a
        bx, by = b
        dx = bx - ax
        dy = by - ay
        if dx == 1 and dy == 0:
            self.grid[ay][ax] &= ~self.EAST
            self.grid[by][bx] &= ~self.WEST
        elif dx == -1 and dy == 0:
            self.grid[ay][ax] &= ~self.WEST
            self.grid[by][bx] &= ~self.EAST
        elif dx == 0 and dy == 1:
            self.grid[ay][ax] &= ~self.SOUTH
            self.grid[by][bx] &= ~self.NORTH
        elif dx == 0 and dy == -1:
            self.grid[ay][ax] &= ~self.NORTH
            self.grid[by][bx] &= ~self.SOUTH
        else:
            raise ValueError("Cells are not adjacent")

    def generate(self,
                 on_step: Optional[Callable[[], None]] = None
                 ) -> None:
        """Generate a new maze and store it in self.grid.

        Calling it again builds a new maze with the next random values
        of the same generator.

        Args:
            on_step: Optional function called after every removed wall,
                for example to draw an animation. It gets no arguments
                and can read the current state from self.grid.
        """
        self._init_grid()
        visited: set[tuple[int, int]] = self._get_42_cells()
        self.cells_42 = visited.copy()
        stack: list[tuple[int, int]] = []

        start = self.entry
        visited.add(start)
        stack.append(start)

        while stack:
            x, y = stack[-1]
            unvisited = [n for n in self._neighbors(x, y) if n not in visited]
            if unvisited:
                nxt = self.rng.choice(unvisited)
                self._remove_wall((x, y), nxt)

                if on_step is not None:
                    on_step()

                visited.add(nxt)
                stack.append(nxt)
            else:
                stack.pop()

        if not self.perfect:
            self._remove_dead_ends(on_step)

    def solve(self) -> str:
        """Find the shortest path from the entry to the exit.

        Uses a breadth-first search over the open walls.

        Returns:
            The path as a string of the letters N, E, S and W, one
            letter per step. An empty string if no path exists.
        """
        visited: set[tuple[int, int]] = {self.entry}
        queue: deque[tuple[int, int]] = deque([self.entry])
        came_from: dict[tuple[int, int], tuple[tuple[int, int], str]] = {}

        while queue:
            x, y = queue.popleft()
            if (x, y) == self.exit:
                break
            for letter, (dx, dy, bit) in self.DIRECTIONS.items():
                if self.grid[y][x] & bit:  # Wand da -> nicht durchgehen
                    continue
                nxt = (x + dx, y + dy)
                if nxt in visited:
                    continue
                visited.add(nxt)
                came_from[nxt] = ((x, y), letter)
                queue.append(nxt)

        if self.exit not in came_from:
            return ""

        path: list[str] = []
        cell = self.exit
        while cell != self.entry:
            prev, letter = came_from[cell]
            path.append(letter)
            cell = prev
        path.reverse()
        return "".join(path)

    def _get_42_cells(self) -> set[tuple[int, int]]:
        """Compute the cells that form the "42" pattern.

        The pattern is centred vertically. Horizontally it is placed so
        that the centre cell of the grid falls into column 3 of the
        pattern, the empty gap between the "4" and the "2". The centre
        therefore always stays an open corridor. The pattern is omitted,
        with an error message on stderr, if the grid is too small
        (smaller than 9x7) or the entry or exit would lie inside it.

        Returns:
            Set of pattern cells as (x, y) tuples, or an empty set if
            the pattern is omitted.
        """
        cells: set[tuple[int, int]] = set()
        if self.width < 9 or self.height < 7:
            print("Error: grid too small for 42 pattern", file=sys.stderr)
            return set()
        offset_x = self.width // 2 - 3
        offset_y = (self.height - 5) // 2
        for py, row in enumerate(self.PATTERN_42):
            for px, char in enumerate(row):
                if char == "#":
                    cells.add((offset_x + px, offset_y + py))
        if self.entry in cells or self.exit in cells:
            print(
                "Error: entry/exit inside 42 pattern, pattern omitted",
                file=sys.stderr,
            )
            return set()
        return cells

    def _is_dead_end(self, x: int, y: int) -> bool:
        """Check whether a cell is a dead end.

        Args:
            x: x coordinate of the cell.
            y: y coordinate of the cell.

        Returns:
            True if the cell has exactly one open wall, False otherwise.
        """
        walls: int = bin(self.grid[y][x]).count("1")
        if walls == 3:
            return True
        return False

    def _is_open_3x3(self, x0: int, y0: int) -> bool:
        """Check whether the 3x3 block starting at (x0, y0) is fully open.

        A block is fully open when every inner wall between its
        9 cells is open. The outer walls of the block are ignored.

        Args:
            x0: x coordinate of the block's top-left cell.
            y0: y coordinate of the block's top-left cell.

        Returns:
            True if all inner walls are open, False otherwise
            (also False if the block does not fit in the grid).
        """
        if not self._in_bounds((x0, y0), self.width, self.height):
            return False
        if not self._in_bounds((x0 + 2, y0 + 2), self.width, self.height):
            return False
        for x in range(x0, x0 + 3):
            for y in range(y0, y0 + 3):
                cell = self.grid[y][x]
                if x < x0 + 2 and cell & self.EAST:
                    return False
                if y < y0 + 2 and cell & self.SOUTH:
                    return False
        return True

    def _can_remove_wall(self, a: tuple[int, int], b: tuple[int, int]) -> bool:
        """Check whether the wall between two adjacent cells may be removed.

        Args:
            a: First cell (x, y).
            b: Neighbouring cell (x, y).

        Returns:
            True if removing the wall keeps the maze valid: the wall
            is closed, it is not an outer wall, neither cell belongs to
            the "42" pattern and no fully open 3x3 area would appear.
        """
        if not self._in_bounds(b, self.width, self.height):
            return False
        if a in self.cells_42 or b in self.cells_42:
            return False
        ax, ay = a
        bx, by = b
        dx = bx - ax
        dy = by - ay
        wall_bit = 0
        for ddx, ddy, bit in self.DIRECTIONS.values():
            if ddx == dx and ddy == dy:
                wall_bit = bit
        if not self.grid[ay][ax] & wall_bit:
            return False

        self._remove_wall(a, b)
        creates_open_area = False
        for x0 in range(ax - 2, ax + 1):
            for y0 in range(ay - 2, ay + 1):
                if self._is_open_3x3(x0, y0):
                    creates_open_area = True
        self._add_wall(a, b)
        return not creates_open_area

    def _add_wall(self, a: tuple[int, int], b: tuple[int, int]) -> None:
        """Close the wall between two adjacent cells on both sides.

        Args:
            a: First cell as (x, y).
            b: Neighbouring cell as (x, y).

        Raises:
            ValueError: If the cells are not adjacent.
        """
        ax, ay = a
        bx, by = b
        dx = bx - ax
        dy = by - ay
        if dx == 1 and dy == 0:
            self.grid[ay][ax] |= self.EAST
            self.grid[by][bx] |= self.WEST
        elif dx == -1 and dy == 0:
            self.grid[ay][ax] |= self.WEST
            self.grid[by][bx] |= self.EAST
        elif dx == 0 and dy == 1:
            self.grid[ay][ax] |= self.SOUTH
            self.grid[by][bx] |= self.NORTH
        elif dx == 0 and dy == -1:
            self.grid[ay][ax] |= self.NORTH
            self.grid[by][bx] |= self.SOUTH
        else:
            raise ValueError("Cells are not adjacent")

    def _remove_dead_ends(
        self, on_step: Optional[Callable[[], None]] = None
    ) -> None:
        """Open one extra wall at every dead end, creating loops.

        Dead ends where no wall can be removed safely are left as they are.

        Args:
            on_step: Optional function called after every removed wall.
        """
        for y in range(self.height):
            for x in range(self.width):
                if not self._is_dead_end(x, y):
                    continue
                directions = list(self.DIRECTIONS.values())
                self.rng.shuffle(directions)
                for dx, dy, _ in directions:
                    neighbour = (x + dx, y + dy)
                    if self._can_remove_wall((x, y), neighbour):
                        self._remove_wall((x, y), neighbour)
                        if on_step is not None:
                            on_step()
                        break


if __name__ == "__main__":
    gen = MazeGenerator(15, 11, (0, 0), (14, 10), seed=1)
    gen.generate()
    for row in gen.grid:
        print("".join("#" if c == 15 else "." for c in row))
    print(len(gen._get_42_cells()))  # 20
