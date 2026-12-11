*This project has been created as part of the 42 curriculum by eboualla, tireis.*

# A-Maze-ing

## Description

A-Maze-ing is a Python project that generates and displays mazes in the terminal.

The program reads a configuration file, generates a maze based on the provided parameters, displays it in the terminal and exports it to an output file.

The project also provides a reusable Python package called `mazegen`, which allows other projects to generate mazes independently of the terminal interface.

### Features

- Configurable maze width and height.
- Custom entry and exit positions.
- Perfect and imperfect maze generation.
- Reproducible generation using a random seed.
- Terminal maze visualization.
- Display of the maze solution.
- Special 42 pattern in the maze.
- Configurable terminal wall colors (if implemented).
- Export of the generated maze to a file.

## Instructions

### Requirements

- Python 3.10 or newer
- pip
- venv (recommended)

### Installation

Clone the repository:

```bash
git clone [repository-url]
cd [repository-name]
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

If the project has no external dependencies, this step can be skipped.

### Execution

Run the program with a configuration file:

```bash
python3 a_maze_ing.py config.txt
```

## Configuration File

The configuration file uses the `KEY=VALUE` format.

Example:

```ini
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
WALL_COLOR=blue
```

### Configuration parameters

| Key | Required | Description |
|---|---|---|
| WIDTH | Yes | Maze width |
| HEIGHT | Yes | Maze height |
| ENTRY | Yes | Entry coordinates (x,y) |
| EXIT | Yes | Exit coordinates (x,y) |
| OUTPUT_FILE | Yes | Output file path |
| PERFECT | Yes | Whether the maze must be perfect |
| SEED | No | Optional random seed |
| WALL_COLOR | No | Optional terminal wall color |

Coordinates start at `(0,0)` in the top-left corner. X increases from left to right and Y increases from top to bottom.

Empty lines and lines beginning with `#` are ignored.

A perfect maze contains exactly one path between any two cells. An imperfect maze can contain loops and multiple possible paths.

## Maze Generation Algorithm

**Algorithm:** [Insert the actual algorithm used by your team.]

[Explain how the algorithm works, how cells are visited, how walls are removed and how connectivity is maintained.]

### Why this algorithm?

[Explain why your team chose this algorithm, considering complexity, performance, randomness and implementation.]

## Reusable Package

The reusable part of this project is the `mazegen` package.

It contains the maze generation logic independently of the terminal interface and configuration parser.

The package can be imported into other Python projects to create mazes, access their internal structure and retrieve a solution.

For installation and usage instructions, see [`mazegen/README.md`](mazegen/README.md).

The package can be built using:

```bash
pip install build
python -m build
```

This generates a `.whl` and a `.tar.gz` archive in the `dist/` directory.

## Project Structure

```text
.
├── a_maze_ing.py
├── config.py
├── maze_visualizer.py
├── mazegen/
│   ├── __init__.py
│   ├── generator.py
│   └── README.md
├── config.txt
├── README.md
├── LICENSE.md
├── pyproject.toml
└── .gitignore
```

## Team and Project Management

### Team roles

| Team member | Role | Responsibilities |
|---|---|---|
| [Member 1] | Maze generation | Implementation of the generation algorithm |
| [Member 2] | Visualization | Terminal visualization and solution display |
| [Member 3] | Configuration and integration | Configuration parsing and project integration |

### Planning

**Initial plan:**

1. Analyze the project requirements.
2. Design the maze representation.
3. Implement the generation algorithm.
4. Implement configuration parsing.
5. Implement terminal visualization.
6. Integrate all components.
7. Test and document the project.

**Evolution of the plan:**

[Describe how the original plan changed during development and which challenges affected the schedule.]

### What worked well

[Describe successful aspects of teamwork, implementation, communication and testing.]

### What could be improved

[Describe difficulties and what the team would improve in a future project.]

### Tools used

- Python 3.10+
- Git and GitHub
- Visual Studio Code / [other editor]
- Python virtual environments
- [Other tools used]

## Resources

- [Python Documentation](https://docs.python.org/3/)
- [Python Random Module](https://docs.python.org/3/library/random.html)
- [Python Packaging User Guide](https://packaging.python.org/)
- [Python venv Documentation](https://docs.python.org/3/library/venv.html)
- [MIT License](https://opensource.org/license/mit)

### AI usage

ChatGPT was used as a development assistant for:
- Understanding Python concepts and project requirements.
- Structuring and improving the terminal visualization.
- Reviewing configuration handling.
- Preparing documentation and the `.gitignore`.
- Explaining testing approaches and helping identify potential bugs.

AI-generated suggestions were reviewed and adapted by the team. The team is responsible for the final implementation and testing.

## License

This project is distributed under the MIT License. See [LICENSE.md](LICENSE.md) for details.