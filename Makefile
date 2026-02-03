.PHONY: help build up down logs ps clean backup restore health

help:
	@echo "Multi-Tier Docker Orchestration - Available Commands:"
	@echo "  make build          - Build all Docker images"
	@echo "  make up             - Start all services (development)"
	@echo "  make down           - Stop all services"
	@echo "  make logs           - View logs from all services"
	@echo "  make ps             - List running services"
	@echo "  make clean          - Remove all containers, volumes, and images"
	@echo "  make backup         - Backup the database"
	@echo "  make health         - Check service health"
	@echo "  make staging        - Start staging environment"
	@echo "  make production     - Start production environment"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

ps:
	docker-compose ps

clean:
	docker-compose down -v --rmi all

backup:
	./scripts/backup-db.sh

health:
	@curl -s http://localhost/api/health

staging:
	docker-compose -f docker-compose.staging.yml up -d

production:
	docker-compose -f docker-compose.prod.yml up -d
