# A-Maze-ing - Makefile

PYTHON ?= python3
MAIN := a_maze_ing.py
CONFIG ?= config.txt

.PHONY: install run debug clean lint lint-strict

# Install the tools required for linting and type checking.
install:
	$(PYTHON) -m pip install flake8 mypy

# Run the maze generator.
run:
	$(PYTHON) $(MAIN) $(CONFIG)

# Run the maze generator with Python's debugger.
debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

# Remove Python and tool caches.
clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.py[co]" -delete
	rm -rf .mypy_cache .pytest_cache .ruff_cache

# Run the mandatory code style and type checks.
lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

# Optional: run mypy with all strict checks enabled.
lint-strict:
	flake8 .
	mypy . --strict
