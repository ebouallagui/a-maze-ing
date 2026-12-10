"""Terminal visualization for generated mazes."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from generator import MazeGenerator


class MazeVisualizer:
    """Display a generated maze in the terminal."""

    def __init__(self, generator: "MazeGenerator") -> None:
        """Initialize the visualizer.

        Args:
            generator: An initialized MazeGenerator instance.
        """
        self.generator = generator

    def display(self):
        """Display the maze in the terminal."""

    def draw_maze(self) -> str:
        """Create an ASCII representation of the maze.

        Returns:
            The complete maze as a multiline string.
        """
        grid = self.generator.grid
        width = self.generator.width
        height = self.generator.height

        north = self.generator.NORTH
        east = self.generator.EAST
        south = self.generator.SOUTH
        west = self.generator.WEST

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

                # Draw cell interior
                middle += "   "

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


    def get_path_cells(self) -> set[tuple[int, int]]:
        """Return all coordinates along the solution path."""

        x, y = self.generator.entry
        cells = {(x, y)}

        path = self.generator.solve()

        for direction in path:
            dx, dy = directions[direction]
            x += dx
            y += dy
            cells.add((x, y))

        return cells

    def draw_solution(self):
        """Display the solution path."""

    def run(self):
        """Start the interactive visualization."""


    # Terminal Menü
    while True:
        choice = input("Choose an option: ")

        if choice == "1":
        # Generate new maze

        elif choice == "2":
        # Show solution

        elif choice == "3":
        # Hide solution

        elif choice == "4":
        # Change color

        elif choice == "5":
            break

        else:
            print("Invalid option.")