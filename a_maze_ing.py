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
    """Create a MazeGenerator from the config and generate the maze.

    Args:
        config: Validated configuration.

    Returns:
        The generator with a generated maze.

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
    maze.generate()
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

    # Schritt 1: für jede Zeile von maze.grid einen String bauen,
    #            jede Zahl als EINE Hex-Ziffer in Großbuchstaben
    #            (Frage: welcher f-String-Format-Code macht 10 -> "A"?)

    # Schritt 2: eine leere Zeile anhängen

    # Schritt 3: Entry und Exit als "x,y" anhängen

    # Schritt 4: den Pfad aus maze.solve() anhängen

    # Schritt 5: alles mit "\n" verbinden - und an das Ende denken!
    ...


def write_output(maze: MazeGenerator, path: str) -> None:
    """Write the maze to the output file.

    Args:
        maze: A generated maze.
        path: Output file path.

    Raises:
        OSError: If the file cannot be written.
    """
    # Schritt 1: Datei mit einem Context Manager zum Schreiben öffnen

    # Schritt 2: maze_to_text(maze) hineinschreiben
    ...


def main() -> int:
    """Run the program.

    Returns:
        Exit status: 0 on success, 1 on error.
    """
    # Schritt 1: Genau ein Argument? (sys.argv)
    #            Sonst Usage-Meldung auf stderr und return 1

    # Schritt 2: in einem try-Block:
    #            - parse_config(...)
    #            - build_maze(...)
    #            - write_output(...)

    # Schritt 3: Fehler abfangen, jeweils klare Meldung auf stderr,
    #            return 1:
    #            - ConfigError  (kommt aus config.py)
    #            - ValueError   (kommt aus dem Generator)
    #            - OSError      (Ausgabedatei nicht schreibbar)

    # Schritt 4: Visualizer erstellen und starten
    #            Frage: was passiert bei Strg+C / Strg+D in input()?

    # Schritt 5: return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
