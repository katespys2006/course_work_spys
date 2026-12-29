.PHONY: install test lint task run analyze

install:
	python -m pip install -e ".[analysis,dev]"

test:
	python -m pytest

lint:
	python -m ruff check .

task:
	@printf '%s\n' 'ще не реалізовано'; exit 1

run:
	@printf '%s\n' 'ще не реалізовано'; exit 1

analyze:
	@printf '%s\n' 'ще не реалізовано'; exit 1
