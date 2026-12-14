.PHONY: test lint validate check

test:
	python -m pytest -q

lint:
	python -m ruff check src tests

validate:
	python -m rod_skill.cli validate --all

check: lint test validate
