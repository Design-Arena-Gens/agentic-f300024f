.PHONY: install-backend install-frontend lint test up down

install-backend:
	python -m venv .venv && . .venv/bin/activate && pip install -r backend/requirements-dev.txt

install-frontend:
	python -m venv .venv && . .venv/bin/activate && pip install -r frontend/requirements.txt

lint:
	. .venv/bin/activate && python -m compileall backend/app

test:
	. .venv/bin/activate && pytest backend/tests

up:
	docker-compose up --build

down:
	docker-compose down
