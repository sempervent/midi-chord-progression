.PHONY: dev docs test lint clean

dev:
	docker compose up --build

docs:
	cd docs && mkdocs build

test:
	cd backend && pytest
	cd frontend && npm test

lint:
	cd backend && ruff check . && ruff format --check .
	cd frontend && npm run lint

lint-fix:
	cd backend && ruff check --fix . && ruff format .
	cd frontend && npm run lint -- --write

clean:
	docker compose down -v
	rm -rf docs/site

