.PHONY: install lint fmt typecheck test check up down run

install:
	uv sync
	uv run pre-commit install

lint:
	uv run ruff check .
	uv run ruff format --check .

fmt:
	uv run ruff check --fix .
	uv run ruff format .

typecheck:
	uv run mypy

test:
	uv run pytest

check: lint typecheck test

up:
	docker compose up -d --wait

down:
	docker compose down

run:
	uv run uvicorn knowledge_rag.app:app --reload
