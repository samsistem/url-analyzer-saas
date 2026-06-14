.PHONY: help build up down logs test lint format clean install restart

help:
	@echo "URL Analyzer SaaS - Available commands"
	@echo ""
	@echo "  make install      Install dependencies (Docker)"
	@echo "  make build        Build Docker images"
	@echo "  make up           Start all services"
	@echo "  make down         Stop all services"
	@echo "  make logs         View logs (all services)"
	@echo "  make logs-backend View backend logs"
	@echo "  make logs-frontend View frontend logs"
	@echo "  make logs-db      View database logs"
	@echo "  make logs-redis   View Redis logs"
	@echo ""
	@echo "  make restart      Restart all services"
	@echo "  make rebuild      Rebuild images and restart"
	@echo "  make clean        Remove containers and volumes"
	@echo "  make status       Show service status"
	@echo ""
	@echo "  make migrate      Run database migrations"
	@echo "  make db-shell     Open database shell"
	@echo "  make redis-cli    Open Redis CLI"
	@echo ""
	@echo "  make lint         Run linters"
	@echo "  make format       Format code"
	@echo "  make test         Run tests"
	@echo ""

install:
	@chmod +x scripts/install.sh
	@bash scripts/install.sh

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-db:
	docker-compose logs -f postgres

logs-redis:
	docker-compose logs -f redis

restart: down up
	@echo "Services restarted"

rebuild: down build up
	@echo "Services rebuilt and restarted"

clean:
	docker-compose down -v
	rm -rf postgres_data redis_data logs/*
	@echo "Cleaned up"

status:
	docker-compose ps

migrate:
	docker-compose exec backend alembic upgrade head

db-shell:
	docker-compose exec postgres psql -U $${DB_USER:-url_analyzer} -d $${DB_NAME:-url_analyzer}

redis-cli:
	docker-compose exec redis redis-cli

lint:
	docker-compose exec backend pylint app/
	docker-compose exec frontend npm run lint

format:
	docker-compose exec backend black app/
	docker-compose exec backend isort app/
	docker-compose exec frontend npx prettier --write .

test:
	docker-compose exec backend pytest

backend-shell:
	docker-compose exec backend bash

frontend-shell:
	docker-compose exec frontend bash

backend-pip-install:
	docker-compose exec backend pip install $(PACKAGE)

frontend-npm-install:
	docker-compose exec frontend npm install $(PACKAGE)
