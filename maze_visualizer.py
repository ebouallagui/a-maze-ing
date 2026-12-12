"""Terminal visualization for generated mazes."""

import shutil
import time
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from mazegen.generator import MazeGenerator


class MazeVisualizer:
    """Display a generated maze in the terminal."""

    COLORS: dict[str, str] = {
        "white": "\033[97m",
        "red": "\033[91m",
        "green": "\033[92m",
        "blue": "\033[94m",
        "yellow": "\033[93m",
        "cyan": "\033[96m",
    }

    RESET = "\033[0m"
    # Cursor to the top-left corner, then erase everything below it.
    # "\033[2J" is not used: many Linux terminals (GNOME Terminal,
    # Konsole, VS Code) move the old screen into the scrollback instead
    # of erasing it, so the last maze would appear twice.
    CLEAR_SCREEN = "\033[H\033[J"
    CURSOR_HOME = "\033[H"
    HIDE_CURSOR = "\033[?25l"
    SHOW_CURSOR = "\033[?25h"

    # Longest pause between two animation frames, in seconds.
    MAX_STEP_DELAY = 0.03
    # Target duration of a whole animation, in seconds.
    ANIMATION_TIME = 4.0

    def __init__(self, generator: "MazeGenerator",
                 wall_color: str = "white",
                 pattern_color: str = "cyan",
                 animation: bool = True
                 ) -> None:
        """Initialize the visualizer.

        Args:
            generator: An initialized MazeGenerator instance.
            wall_color: Name of the colour used for the walls.
            pattern_color: Name of the colour used for the "42".
            animation: If True, re-generating the maze is animated.
        """
        self.generator = generator
        self.show_solution = False
        self.set_wall_color(wall_color)
        self.set_pattern_color(pattern_color)
        self.animation = animation
        self.animation_speed = self.MAX_STEP_DELAY

    def toggle_solution(self) -> None:
        """Toggle the visibility of the solution path."""
        self.show_solution = not self.show_solution

    def set_wall_color(self, color: str) -> None:
        """Set the color of the maze walls.

        Args:
            color: Name of the desired wall color.

        Raises:
            ValueError: If the color is unsupported.
        """
        color = color.lower()

        if color not in self.COLORS:
            raise ValueError(f"Unsupported wall color: {color}")

        self.wall_color = color

    def _color_wall(self, text: str) -> str:
        """Apply the selected color to a wall segment.

        Args:
            text: Wall characters to color.

        Returns:
            The colored wall segment.
        """
        return f"{self.COLORS[self.wall_color]}{text}{self.RESET}"

    def set_pattern_color(self, color: str) -> None:
        """Set the color of the 42 pattern."""
        color = color.lower()

        if color not in self.COLORS:
            raise ValueError(f"Unsupported pattern color: {color}")

        self.pattern_color = color

    def _color_pattern(self, text: str) -> str:
        """Apply the selected color to the 42 pattern."""
        return f"{self.COLORS[self.pattern_color]}{text}{self.RESET}"

    def _animate_step(self) -> None:
        """Display one step of maze generation.

        The cursor jumps back to the top-left corner and the new frame
        overwrites the old one. Clearing the whole screen for every
        frame would make the terminal flicker.
        """
        print(self.CURSOR_HOME, end="")
        print(self.draw_maze(), flush=True)
        time.sleep(self.animation_speed)

    def _fits_terminal(self) -> bool:
        """Check whether a whole maze frame fits into the terminal.

        The animation jumps back to the top-left corner for every frame.
        If the frame is taller or wider than the terminal, the terminal
        scrolls and every frame is printed below the previous one.

        Returns:
            True if the frame fits, False otherwise.
        """
        size = shutil.get_terminal_size()
        frame_width = 4 * self.generator.width + 1
        frame_height = 2 * self.generator.height + 1
        # +1 line: print() ends the frame with a newline.
        return (frame_width <= size.columns
                and frame_height + 1 <= size.lines)

    def regenerate(self) -> str:
        """Generate a new maze and optionally animate it.

        The delay between frames is chosen so that the animation takes
        about ANIMATION_TIME seconds, also for large mazes. The solution
        path is hidden while the maze is still being built. If the
        terminal is too small, the maze is generated without animation.

        Returns:
            A message for the user, or an empty string.
        """
        if not self.animation:
            self.generator.generate()
            return ""

        if not self._fits_terminal():
            self.generator.generate()
            return ("Terminal too small for the animation. "
                    "Enlarge the window or reduce the font size.")

        cells = self.generator.width * self.generator.height
        self.animation_speed = min(self.MAX_STEP_DELAY,
                                   self.ANIMATION_TIME / cells)
        show_solution = self.show_solution
        self.show_solution = False
        print(self.CLEAR_SCREEN + self.HIDE_CURSOR, end="")
        try:
            self.generator.generate(on_step=self._animate_step)
        finally:
            # Also runs after Ctrl+C, so the terminal is never left
            # without a cursor.
            self.show_solution = show_solution
            print(self.SHOW_CURSOR, end="", flush=True)
        return ""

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

        pattern_cells = self.generator.cells_42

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
                    top += self._color_wall("+---")
                else:
                    top += self._color_wall("+   ")

                # Draw west wall
                if cell & west:
                    middle += self._color_wall("|")
                else:
                    middle += " "

                # Determine which character to show inside the cell.
                marker = " "

                if (x, y) in pattern_cells:
                    marker = self._color_pattern("█")

                if (x, y) in solution_cells:
                    marker = "★"

                if (x, y) == entry_pos:
                    marker = "●"

                if (x, y) == exit_pos:
                    marker = "○"

                middle += f" {marker} "

            # Close the right border
            middle += self._color_wall("|")

            # Close the top-right corner
            top += self._color_wall("+")

            lines.append(top)
            lines.append(middle)

        # Draw the bottom border
        bottom = ""

        for x in range(width):
            cell = grid[height - 1][x]

            if cell & south:
                bottom += self._color_wall("+---")
            else:
                bottom += self._color_wall("+   ")

        bottom += self._color_wall("+")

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

    def show_controls(self) -> None:
        """Display all available controls."""
        animation = "on" if self.animation else "off"
        print("  ● = Entrance | ○ = Exit | ★ = Solution path\n")
        print("\n========== MAZE CONTROLS ==========")
        print("[s] Show / Hide solution")
        print("[r] Generate new maze")
        print("[c] Change wall color")
        print("[f] Change 42 color")
        print(f"[a] Toggle animation (now: {animation})")
        print("[q] Quit")
        print("===================================")
        if not self.generator.cells_42:
            # The generator prints this error too, but the screen is
            # cleared afterwards, so it is repeated here.
            print("Error: '42' pattern omitted (maze too small "
                  "or entry/exit inside the pattern).")

    def _redraw(self, message: str = "") -> None:
        """Clear the screen and show the maze, controls and a message.

        Args:
            message: Optional line shown below the controls.
        """
        print(self.CLEAR_SCREEN, end="")
        print(self.draw_maze())
        self.show_controls()
        if message:
            print(message)

    def run(self, message: str = "") -> None:
        """Run the interactive maze visualization until the user quits.

        Args:
            message: Optional line shown below the controls at start.
        """
        wall_colors = list(self.COLORS.keys())
        pattern_colors = list(self.COLORS.keys())

        wall_index = wall_colors.index(self.wall_color)
        pattern_index = pattern_colors.index(self.pattern_color)

        if self.animation and not message:
            # The last animation frame is still on the screen.
            self.show_controls()
        else:
            # No animation ran (turned off or terminal too small),
            # so the maze has not been drawn yet.
            self._redraw(message)

        while True:
            command = input("\nYour Input: ").lower().strip()
            message = ""

            if command == "s":
                self.show_solution = not self.show_solution

            elif command == "r":
                message = self.regenerate()

            elif command == "c":
                wall_index = (wall_index + 1) % len(wall_colors)
                self.set_wall_color(wall_colors[wall_index])

            elif command == "f":
                pattern_index = (pattern_index + 1) % len(pattern_colors)
                self.set_pattern_color(pattern_colors[pattern_index])

            elif command == "a":
                self.animation = not self.animation

            elif command == "q":
                print("Program terminated.")
                break

            else:
                message = "Invalid input."

            self._redraw(message)
