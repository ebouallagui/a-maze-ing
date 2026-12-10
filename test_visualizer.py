
"""Tests for the maze visualizer."""

from mazegen.generator import MazeGenerator
from maze_visualizer import MazeVisualizer


def create_visualizer() -> MazeVisualizer:
    """Create a visualizer with a test maze.

    Returns:
        A visualizer with a generated maze.
    """
    generator = MazeGenerator(
        width=10,
        height=8,
        entry=(0, 0),
        exit=(9, 7),
        perfect=False,
        seed=42,
    )

    generator.generate()

    return MazeVisualizer(generator, wall_color="white")


def test_initialization() -> None:
    """Test visualizer initialization."""
    visualizer = create_visualizer()

    assert visualizer.show_solution is False
    assert visualizer.wall_color == "white"


def test_draw_maze() -> None:
    """Test ASCII maze generation."""
    visualizer = create_visualizer()

    result = visualizer.draw_maze()

    assert isinstance(result, str)
    assert len(result) > 0
    assert "+" in result
    assert "|" in result


def test_solution_toggle() -> None:
    """Test showing and hiding the solution."""
    visualizer = create_visualizer()

    assert visualizer.show_solution is False

    visualizer.toggle_solution()
    assert visualizer.show_solution is True

    visualizer.toggle_solution()
    assert visualizer.show_solution is False


def test_solution_cells() -> None:
    """Test conversion of solution directions to coordinates."""
    visualizer = create_visualizer()

    solution = visualizer.get_solution_cells()

    assert visualizer.generator.entry in solution
    assert visualizer.generator.exit in solution


def test_wall_color() -> None:
    """Test changing wall colors."""
    visualizer = create_visualizer()

    visualizer.set_wall_color("red")
    assert visualizer.wall_color == "red"

    visualizer.set_wall_color("blue")
    assert visualizer.wall_color == "blue"


def test_invalid_wall_color() -> None:
    """Test rejection of unsupported wall colors."""
    visualizer = create_visualizer()

    try:
        visualizer.set_wall_color("purple")
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid wall color was accepted.")


def main() -> None:
    """Run all visualizer tests."""
    tests = [
        test_initialization,
        test_draw_maze,
        test_solution_toggle,
        test_solution_cells,
        test_wall_color,
        test_invalid_wall_color,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print("\nAll visualizer tests passed!")


if __name__ == "__main__":
    main()
