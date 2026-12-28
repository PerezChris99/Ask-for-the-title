SHELL := /bin/sh
.PHONY: up down logs test lint migrate seed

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

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python ../scripts/seed_calls.py
