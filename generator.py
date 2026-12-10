"""Maze generation module"""

import random
import sys
from collections import deque
from typing import Optional


class MazeGenerator:
    """Generates a maze on a rectangular grid.

    Attributes:
        grid: grid[y][x] holds the wall bits (N=1, E=2, S=4, W=8).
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
        """Create a maze generator."""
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
        """Return True if cell (x, y) lies inside the grid."""
        x, y = cell
        return 0 <= x < width and 0 <= y < height

    def _init_grid(self) -> None:
        """Initializing the grid"""
        self.grid = [
            [self.ALL_WALLS for _ in range(self.width)]
            for _ in range(self.height)
        ]

    def _neighbors(self, x: int, y: int) -> list[tuple[int, int]]:
        """Return valid neighbouring cells of (x, y)."""
        result: list[tuple[int, int]] = []
        for dx, dy in [(0, 1), (1, 0), (-1, 0), (0, -1)]:
            nx = x + dx
            ny = y + dy
            if self.width > nx >= 0 and self.height > ny >= 0:
                result.append((nx, ny))
        return result

    def _remove_wall(self, a: tuple[int, int], b: tuple[int, int]) -> None:
        """Remove the wall between two adjacent cells (both sides)."""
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

    def generate(self) -> None:
        """Generate the maze."""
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
                visited.add(nxt)
                stack.append(nxt)
            else:
                stack.pop()

        if not self.perfect:
            self._remove_dead_ends()

    def solve(self) -> str:
        """Return shortest path entry -> exit as a string of N/E/S/W."""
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
        """Return the cells forming the 42 pattern."""
        cells: set[tuple[int, int]] = set()
        if self.width < 7 or self.height < 5:
            print("Error: grid too small for 42 pattern", file=sys.stderr)
            return set()
        offset_x = (self.width - 7) // 2
        offset_y = (self.height - 5) // 2
        for py, row in enumerate(self.PATTERN_42):
            for px, char in enumerate(row):
                if char == "#":
                    cells.add((offset_x + px, offset_y + py))
        if self.entry in cells or self.exit in cells:
            print("Error: entry/exit inside 42 pattern, pattern omitted")
            return set()
        return cells

    def _is_dead_end(self, x: int, y: int) -> bool:
        """Return True if the cell has exactly one opening."""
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
            True if removing the wall keeps the maze valid.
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
        """Add the wall between two adjacent cells (both sides)."""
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

    def _remove_dead_ends(self) -> None:
        """Open one extra wall at every dead end, creating loops.

        Dead ends where no wall can be removed safely are left as they are.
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
                        break


if __name__ == "__main__":
    gen = MazeGenerator(15, 11, (0, 0), (14, 10), seed=1)
    gen.generate()
    for row in gen.grid:
        print("".join("#" if c == 15 else "." for c in row))
    print(len(gen._get_42_cells()))  # 20