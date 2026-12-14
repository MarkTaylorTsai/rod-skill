.PHONY: install test cov lint format typecheck validate build check

install:
	python -m pip install -e '.[dev]'

test:
	python -m pytest -q

cov:
	python -m pytest --cov --cov-report=term-missing

lint:
	python -m ruff check src tests
	python -m ruff format --check src tests

format:
	python -m ruff check --fix src tests
	python -m ruff format src tests

typecheck:
	python -m mypy

validate:
	python -m rod_skill.cli validate --all

build:
	python -m build

check: lint typecheck test validate
