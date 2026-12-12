"""Configuration file parsing for A-Maze-ing."""

import sys
from dataclasses import dataclass
from typing import Optional

MANDATORY_KEYS: tuple[str, ...] = (
    "WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT",
)
OPTIONAL_KEYS: tuple[str, ...] = ("SEED", "WALL_COLOR")
WALL_COLORS: tuple[str, ...] = (
    "white", "red", "green", "blue", "yellow",
)
TRUE_VALUES: tuple[str, ...] = ("true", "1", "yes")
FALSE_VALUES: tuple[str, ...] = ("false", "0", "no")
MAX_SIZE: int = 200


class ConfigError(Exception):
    """Raised when the configuration file is missing or invalid."""


@dataclass
class MazeConfig:
    """Validated settings read from the configuration file.

    Attributes:
        width: Number of cells per row.
        height: Number of rows.
        entry: Entry cell as (x, y).
        exit: Exit cell as (x, y).
        output_file: Path of the output file.
        perfect: True for a perfect maze.
        seed: Random seed, or None for a random maze.
    """

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int] = None
    wall_color: str = "white"


def _read_pairs(path: str) -> dict[str, str]:
    """Read KEY=VALUE pairs from a configuration file.

    Empty lines and lines starting with '#' are ignored. Keys are
    converted to upper case.

    Args:
        path: Path to the configuration file.

    Returns:
        Dictionary mapping each key to its value, both as strings.

    Raises:
        ConfigError: If the file cannot be read, a line has no '=',
            a key is empty or a key appears twice.
    """
    pairs: dict[str, str] = {}
    try:
        with open(path) as file:
            lines = file.readlines()
    except (OSError, UnicodeDecodeError) as e:
        raise ConfigError(f"Cannot read config file '{path}': {e}")

    for number, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        # Schritt A: Leere Zeilen und Kommentare überspringen
        if not line or line.startswith("#"):
            continue

        # Schritt B: Hat die Zeile überhaupt ein '='?
        if "=" not in line:
            raise ConfigError(
                f"Line {number}: expected KEY=VALUE, got '{line}'"
            )

        # Schritt C: Zeile beim ERSTEN '=' in key und value teilen
        key, value = line.split("=", 1)
        key = key.strip().upper()
        value = value.strip()

        # Schritt D: leerer oder doppelter key
        if not key:
            raise ConfigError(f"Line {number}: empty key")
        if key in pairs:
            raise ConfigError(f"Line {number}: duplicate key '{key}'")

        # Schritt E: speichern (unbekannte Keys nur mit Warnung)
        if key not in MANDATORY_KEYS and key not in OPTIONAL_KEYS:
            print(f"Warning: line {number}: unknown key '{key}' ignored",
                  file=sys.stderr)
            continue
        pairs[key] = value
    return pairs


def _parse_int(key: str, value: str) -> int:
    """Convert a value to an integer.

    Args:
        key: Name of the key (for the error message).
        value: Raw string value.

    Returns:
        The integer value.

    Raises:
        ConfigError: If the value is not an integer.
    """
    try:
        return int(value)
    except ValueError:
        raise ConfigError(f"{key} must be an integer, got '{value}'")


def _parse_size(key: str, value: str) -> int:
    """Convert a maze dimension and check its range.

    Args:
        key: WIDTH or HEIGHT.
        value: Raw string value.

    Returns:
        The size as an integer between 1 and MAX_SIZE.

    Raises:
        ConfigError: If the value is not an integer or out of range.
    """
    size = _parse_int(key, value)
    if not 1 <= size <= MAX_SIZE:
        raise ConfigError(f"{key} must be between 1 and {MAX_SIZE}")
    return size


def _parse_cell(key: str, value: str, width: int,
                height: int) -> tuple[int, int]:
    """Convert 'x,y' to a cell and check it lies inside the maze.

    Args:
        key: ENTRY or EXIT.
        value: Raw string value like '0,0'.
        width: Maze width.
        height: Maze height.

    Returns:
        The cell as (x, y).

    Raises:
        ConfigError: If the format is wrong or the cell is outside.
    """
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} must look like 'x,y', got '{value}'")
    x = _parse_int(key, parts[0].strip())
    y = _parse_int(key, parts[1].strip())
    if not (0 <= x < width and 0 <= y < height):
        raise ConfigError(
            f"{key} ({x},{y}) is outside the maze "
            f"(x: 0..{width - 1}, y: 0..{height - 1})"
        )
    return (x, y)


def _parse_bool(key: str, value: str) -> bool:
    """Convert True/False (case-insensitive) to a bool.

    Args:
        key: Name of the key.
        value: Raw string value.

    Returns:
        The boolean value.

    Raises:
        ConfigError: If the value is not a known boolean word.
    """
    lowered = value.lower()
    if lowered in TRUE_VALUES:
        return True
    if lowered in FALSE_VALUES:
        return False
    raise ConfigError(f"{key} must be True or False, got '{value}'")


def parse_config(path: str) -> MazeConfig:
    """Read and validate a configuration file.

    Args:
        path: Path to the configuration file.

    Returns:
        A MazeConfig with all values converted and checked.

    Raises:
        ConfigError: If the file is missing, a mandatory key is
            missing or a value is invalid.
    """
    pairs = _read_pairs(path)

    missing = [key for key in MANDATORY_KEYS if key not in pairs]
    if missing:
        raise ConfigError(f"Missing mandatory key(s): {', '.join(missing)}")

    width = _parse_size("WIDTH", pairs["WIDTH"])
    height = _parse_size("HEIGHT", pairs["HEIGHT"])
    entry = _parse_cell("ENTRY", pairs["ENTRY"], width, height)
    exit_cell = _parse_cell("EXIT", pairs["EXIT"], width, height)
    if entry == exit_cell:
        raise ConfigError("ENTRY and EXIT must be different cells")

    output_file = pairs["OUTPUT_FILE"]
    if not output_file:
        raise ConfigError("OUTPUT_FILE must not be empty")

    perfect = _parse_bool("PERFECT", pairs["PERFECT"])

    seed: Optional[int] = None
    if pairs.get("SEED"):
        seed = _parse_int("SEED", pairs["SEED"])

    wall_color = pairs.get("WALL_COLOR", "white").lower()

    if wall_color not in WALL_COLORS:
        raise ConfigError(
            f"WALL_COLOR must be one of: {', '.join(WALL_COLORS)}"
        )

    return MazeConfig(width, height, entry, exit_cell, output_file,
                      perfect, seed, wall_color)
