.PHONY: test lint fix up down

test:
	uv run --locked python -m pytest

lint:
	uv run --locked ruff check .
	uv run --locked ruff format --check .

fix:
	uv run --locked ruff check --fix .
	uv run --locked ruff format .

up:
	docker compose up --build --detach --wait

down:
	docker compose down
