# Makefile to set up the virtual environment
# and run common tasks (Unix shell)

PYTHON ?= python3.12
VENV   := .venv
BIN    := $(VENV)/bin

.PHONY: install run test coverage lint format clean

$(BIN)/activate:
	$(PYTHON) -m venv $(VENV)

install: $(BIN)/activate
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -e ".[dev]"

run:
	$(BIN)/uvicorn app.main:app --reload

test:
	$(BIN)/pytest

coverage:
	$(BIN)/pytest --cov=app --cov-report=term-missing

lint:
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .

format:
	$(BIN)/ruff check --fix .
	$(BIN)/ruff format .

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache .coverage *.egg-info
