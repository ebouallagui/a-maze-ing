"""Terminal visualization for generated mazes."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from generator import MazeGenerator

# Note: maze wird bei gleichen Werten immer identisch generiert, aber bei
# abweichender angabe (entry/exit/height, ...) wird es wieder random generiert


class MazeVisualizer:
    """Display a generated maze in the terminal."""

    def __init__(self, generator: "MazeGenerator") -> None:
        """Initialize the visualizer.

        Args:
            generator: An initialized MazeGenerator instance.
        """
        self.generator = generator
        self.show_solution = False

    def toggle_solution(self) -> None:
        """Toggle the visibility of the solution path."""
        self.show_solution = not self.show_solution

    def draw_maze(self) -> str:
        """Create an ASCII representation of the maze.

        Returns:
            The complete maze as a multiline string.
        """
        grid = self.generator.grid
        width = self.generator.width
        height = self.generator.height

        north = self.generator.NORTH
        # east = self.generator.EAST
        south = self.generator.SOUTH
        west = self.generator.WEST

        entry_pos = self.generator.entry
        exit_pos = self.generator.exit

        pattern_cells = self.generator._get_42_cells()

        solution_cells = set()

        if self.show_solution:
            solution_cells = self.get_solution_cells()

        lines: list[str] = []

        for y in range(height):
            top = ""
            middle = ""

            for x in range(width):
                cell = grid[y][x]

                # Draw north wall
                if cell & north:
                    top += "+---"
                else:
                    top += "+   "

                # Draw west wall
                if cell & west:
                    middle += "|"
                else:
                    middle += " "

                # Determine which character to show inside the cell.
                marker = " "

                if (x, y) in pattern_cells:
                    marker = "#"

                if (x, y) in solution_cells:
                    marker = "*"

                if (x, y) == entry_pos:
                    marker = "O"

                if (x, y) == exit_pos:
                    marker = "X"

                middle += f" {marker} "

            # Close the right border
            middle += "|"

            # Close the top-right corner
            top += "+"

            lines.append(top)
            lines.append(middle)

        # Draw the bottom border
        bottom = ""

        for x in range(width):
            cell = grid[height - 1][x]

            if cell & south:
                bottom += "+---"
            else:
                bottom += "+   "

        bottom += "+"

        lines.append(bottom)

        return "\n".join(lines)

    def get_solution_cells(self) -> set[tuple[int, int]]:
        """Convert the solution directions into maze coordinates.

        Returns:
            A set containing all cells on the solution path.
        """
        path = self.generator.solve()

        x, y = self.generator.entry
        solution_cells = {(x, y)}

        directions = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0),
        }

        for direction in path:
            dx, dy = directions[direction]
            x += dx
            y += dy
            solution_cells.add((x, y))

        return solution_cells

    def run(self) -> None:
        """Run the interactive maze visualization."""
        while True:
            print("\033[2J\033[H", end="")
            print(self.draw_maze())

            print("\nControls:")
            print("[s] Toggle solution path")
            print("[q] Quit")

            command = input("\nYour choice: ").strip().lower()

            if command == "s":
                self.toggle_solution()
            elif command == "q":
                print("Goodbye!")
                break
            else:
                input("Unknown command. Press Enter to continue.")
