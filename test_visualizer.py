
"""Test the maze visualizer."""

from generator import MazeGenerator
from maze_visualizer import MazeVisualizer


def main() -> None:
    """Generate and display a test maze."""
    generator = MazeGenerator(
        width=10,
        height=10,
        entry=(0, 2),
        exit=(6, 8),
        seed=42
    )

    generator.generate()

    visualizer = MazeVisualizer(generator)

    print(visualizer.draw_maze())


if __name__ == "__main__":
    main()
