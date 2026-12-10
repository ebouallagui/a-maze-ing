
"""Test the maze visualizer by displaying a maze."""

from mazegen.generator import MazeGenerator
from maze_visualizer import MazeVisualizer


def main() -> None:
    """Generate and display a test maze."""
    generator = MazeGenerator(
        width=10,
        height=8,
        entry=(0, 0),
        exit=(9, 7),
        perfect=False,
        seed=42,
    )

    generator.generate()

    visualizer = MazeVisualizer(
        generator
    )

    visualizer.run()


if __name__ == "__main__":
    main()
