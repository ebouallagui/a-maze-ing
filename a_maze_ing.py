#!/usr/bin/env python3
"""A-Maze-ing: generate a maze from a config file and display it.

Usage:
    python3 a_maze_ing.py config.txt
"""

import sys

from config import ConfigError, MazeConfig, parse_config
from maze_visualizer import MazeVisualizer
from mazegen.generator import MazeGenerator


def build_maze(config: MazeConfig) -> MazeGenerator:
    """Create a MazeGenerator from the config.

    The maze itself is generated later by the visualizer, so that the
    first maze can be animated too.

    Args:
        config: Validated configuration.

    Returns:
        The generator, without a generated maze yet.

    Raises:
        ValueError: If the generator rejects the parameters.
    """
    maze = MazeGenerator(
        config.width,
        config.height,
        config.entry,
        config.exit,
        config.perfect,
        config.seed,
    )
    return maze


def maze_to_text(maze: MazeGenerator) -> str:
    """Build the content of the output file.

    Format: one hex digit per cell, one row per line, then an empty
    line, the entry 'x,y', the exit 'x,y' and the shortest path.
    Every line ends with a newline.

    Args:
        maze: A generated maze.

    Returns:
        The complete file content.
    """
    lines: list[str] = []
    for row in maze.grid:
        line = "".join(f"{c:X}" for c in row)
        lines.append(line)
    lines.append("")
    x, y = maze.entry
    lines.append(f"{x},{y}")
    x, y = maze.exit
    lines.append(f"{x},{y}")
    a = maze.solve()
    lines.append(a)
    return "\n".join(lines) + "\n"


def write_output(maze: MazeGenerator, path: str) -> None:
    """Write the maze to the output file.

    Args:
        maze: A generated maze.
        path: Output file path.

    Raises:
        OSError: If the file cannot be written.
    """
    with open(path, "w") as file:
        file.write(maze_to_text(maze))


def main() -> int:
    """Run the program.

    Returns:
        Exit status: 0 on success, 1 on error.
    """
    if len(sys.argv) != 2:
        print("Usage: python3 ./a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        config = parse_config(sys.argv[1])
        maze = build_maze(config)
        visualizer = MazeVisualizer(maze, config.wall_color)
    except ConfigError as e:
        print(f"Config error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Value error: {e}", file=sys.stderr)
        return 1

    try:
        message = visualizer.regenerate()
        write_output(maze, config.output_file)
        visualizer.run(message)
    except OSError as e:
        print(f"OS error: {e}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nVisualization interrupted.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
