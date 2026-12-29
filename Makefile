.PHONY: install test lint task run analyze

TASK ?= task-01

install:
	python -m pip install -e ".[analysis,dev]"

test:
	python -m pytest

lint:
	python -m ruff check .

task:
	python scripts/validate_task.py $(TASK)

run:
	@printf '%s\n' 'ще не реалізовано'; exit 1

analyze:
	@printf '%s\n' 'ще не реалізовано'; exit 1
