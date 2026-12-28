SHELL := /bin/sh
.PHONY: up down logs test lint format migrate seed clean

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f api

test:
	cd backend && python -m pytest -q

lint:
	cd backend && python -m ruff check app tests scripts

format:
	cd backend && python -m ruff format --check app tests scripts

migrate:
	cd backend && alembic upgrade head

seed:
	python scripts/seed_calls.py

clean:
	docker compose down --remove-orphans
