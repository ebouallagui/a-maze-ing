
"""Test the maze visualizer."""

from generator import MazeGenerator
from maze_visualizer import MazeVisualizer


def main() -> None:
    """Generate and display a test maze."""
    generator = MazeGenerator(
        width=15,
        height=15,
        entry=(1, 7),
        exit=(12, 14),
        seed=42
    )

    generator.generate()

    visualizer = MazeVisualizer(generator)

    visualizer.run()


if __name__ == "__main__":
    main()
