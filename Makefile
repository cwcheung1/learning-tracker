# learning-tracker — companion app tracking subjects/chapters/progress across
# everything I'm learning. Run `make help` to see everything.

BACKEND_PORT  ?= 19000
FRONTEND_PORT ?= 19001

.DEFAULT_GOAL := help

## help: show this help
help:
	@grep -E '^## ' $(MAKEFILE_LIST) | sed -e 's/## //' | awk -F': ' '{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

## install: install backend (uv) + frontend (npm) deps
install:
	cd backend && uv sync
	cd frontend && npm install

## seed: populate the DB with the current Google ADK learning journey (idempotent)
seed:
	cd backend && uv run python -m app.seed

## api: run the FastAPI backend (http://localhost:$(BACKEND_PORT), docs at /docs)
api:
	cd backend && uv run uvicorn app.main:app --reload --port $(BACKEND_PORT)

## web: run the Next.js frontend (http://localhost:$(FRONTEND_PORT))
web:
	cd frontend && npm run dev

## dev: run backend + frontend together (Ctrl-C stops both)
dev:
	@$(MAKE) -j2 api web

## clean: remove build artifacts, caches, and the local DB
clean:
	rm -rf backend/.venv backend/data frontend/node_modules frontend/.next

.PHONY: help install seed api web dev clean
