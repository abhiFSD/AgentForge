# Happen AI - Development Makefile
# Common commands for local development

.PHONY: help dev stop restart logs clean build migrate seed test lint format shell-backend shell-frontend psql redis-cli

# Colors
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
RED := \033[0;31m
NC := \033[0m # No Color

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "$(BLUE)╔════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Happen AI - Development Commands     ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════╝$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# ==============================================================================
# Development Environment
# ==============================================================================

dev: ## Start development environment
	@echo "$(GREEN)▶ Starting development environment...$(NC)"
	@./scripts/start-dev.sh

stop: ## Stop all containers
	@echo "$(RED)▶ Stopping containers...$(NC)"
	@./scripts/stop-dev.sh

restart: ## Restart all containers
	@echo "$(YELLOW)▶ Restarting containers...$(NC)"
	@docker-compose restart

restart-backend: ## Restart backend only
	@echo "$(YELLOW)▶ Restarting backend...$(NC)"
	@docker-compose restart backend

restart-frontend: ## Restart frontend only
	@echo "$(YELLOW)▶ Restarting frontend...$(NC)"
	@docker-compose restart frontend

restart-celery: ## Restart Celery worker
	@echo "$(YELLOW)▶ Restarting Celery...$(NC)"
	@docker-compose restart celery

# ==============================================================================
# Logs
# ==============================================================================

logs: ## View logs from all services
	@./scripts/logs.sh -f

logs-backend: ## View backend logs
	@./scripts/logs.sh -f backend

logs-frontend: ## View frontend logs
	@./scripts/logs.sh -f frontend

logs-celery: ## View Celery logs
	@./scripts/logs.sh -f celery

logs-db: ## View database logs
	@./scripts/logs.sh -f postgres

# ==============================================================================
# Database
# ==============================================================================

migrate: ## Run database migrations
	@echo "$(GREEN)▶ Running migrations...$(NC)"
	@docker-compose exec backend alembic upgrade head

migrate-down: ## Rollback last migration
	@echo "$(YELLOW)▶ Rolling back migration...$(NC)"
	@docker-compose exec backend alembic downgrade -1

migrate-create: ## Create new migration (usage: make migrate-create MSG="description")
	@echo "$(GREEN)▶ Creating migration: $(MSG)...$(NC)"
	@docker-compose exec backend alembic revision --autogenerate -m "$(MSG)"

migrate-history: ## Show migration history
	@docker-compose exec backend alembic history

migrate-current: ## Show current migration
	@docker-compose exec backend alembic current

seed: ## Seed database with initial data
	@echo "$(GREEN)▶ Seeding database...$(NC)"
	@docker-compose exec backend python scripts/seed_templates.py

reset-db: ## Reset database (WARNING: destroys all data)
	@echo "$(RED)⚠ WARNING: This will delete all data!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		echo "$(YELLOW)▶ Resetting database...$(NC)"; \
		docker-compose exec backend alembic downgrade base; \
		docker-compose exec backend alembic upgrade head; \
		make seed; \
		echo "$(GREEN)✓ Database reset complete$(NC)"; \
	fi

psql: ## Open PostgreSQL shell
	@docker-compose exec postgres psql -U happenai -d happenai

# ==============================================================================
# Testing
# ==============================================================================

test: ## Run all tests
	@echo "$(GREEN)▶ Running tests...$(NC)"
	@docker-compose exec backend pytest tests/ -v

test-coverage: ## Run tests with coverage report
	@echo "$(GREEN)▶ Running tests with coverage...$(NC)"
	@docker-compose exec backend pytest tests/ --cov=app --cov-report=html --cov-report=term

test-backend: ## Run backend tests only
	@docker-compose exec backend pytest tests/ -v

test-watch: ## Run tests in watch mode
	@docker-compose exec backend ptw tests/ -- -v

# ==============================================================================
# Linting & Formatting
# ==============================================================================

lint: ## Run linters
	@echo "$(GREEN)▶ Running linters...$(NC)"
	@docker-compose exec backend flake8 app/
	@docker-compose exec frontend npm run lint

lint-fix: ## Fix linting issues
	@echo "$(GREEN)▶ Fixing linting issues...$(NC)"
	@docker-compose exec frontend npm run lint:fix

format: ## Format code
	@echo "$(GREEN)▶ Formatting code...$(NC)"
	@docker-compose exec backend black app/
	@docker-compose exec backend isort app/

format-check: ## Check code formatting
	@docker-compose exec backend black --check app/
	@docker-compose exec backend isort --check app/

type-check: ## Run type checker
	@echo "$(GREEN)▶ Running type checker...$(NC)"
	@docker-compose exec backend mypy app/
	@docker-compose exec frontend npm run type-check

# ==============================================================================
# Build & Clean
# ==============================================================================

build: ## Build Docker images
	@echo "$(GREEN)▶ Building images...$(NC)"
	@docker-compose build

build-no-cache: ## Build images without cache
	@echo "$(GREEN)▶ Building images (no cache)...$(NC)"
	@docker-compose build --no-cache

clean: ## Clean up containers, volumes, and images
	@echo "$(RED)⚠ WARNING: This will remove all containers, volumes, and images!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		echo "$(YELLOW)▶ Cleaning up...$(NC)"; \
		docker-compose down -v --rmi local; \
		echo "$(GREEN)✓ Cleanup complete$(NC)"; \
	fi

prune: ## Remove unused Docker resources
	@echo "$(YELLOW)▶ Pruning unused Docker resources...$(NC)"
	@docker system prune -f
	@docker volume prune -f

# ==============================================================================
# Shell Access
# ==============================================================================

shell-backend: ## Open shell in backend container
	@docker-compose exec backend bash

shell-frontend: ## Open shell in frontend container
	@docker-compose exec frontend sh

shell-db: ## Open PostgreSQL shell
	@docker-compose exec postgres psql -U happenai -d happenai

redis-cli: ## Open Redis CLI
	@docker-compose exec redis redis-cli

# ==============================================================================
# Utilities
# ==============================================================================

status: ## Show container status
	@echo "$(BLUE)Container Status:$(NC)"
	@docker-compose ps
	@echo ""
	@echo "$(BLUE)Resource Usage:$(NC)"
	@docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

health: ## Check health of all services
	@echo "$(BLUE)Checking service health...$(NC)"
	@echo ""
	@echo -n "Backend:  "
	@curl -sf http://localhost:8000/health > /dev/null && echo "$(GREEN)✓ Healthy$(NC)" || echo "$(RED)✗ Unhealthy$(NC)"
	@echo -n "Frontend: "
	@curl -sf http://localhost:3000 > /dev/null && echo "$(GREEN)✓ Healthy$(NC)" || echo "$(RED)✗ Unhealthy$(NC)"
	@echo -n "Qdrant:   "
	@curl -sf http://localhost:6333/ > /dev/null && echo "$(GREEN)✓ Healthy$(NC)" || echo "$(RED)✗ Unhealthy$(NC)"
	@echo -n "Redis:    "
	@docker-compose exec -T redis redis-cli ping > /dev/null 2>&1 && echo "$(GREEN)✓ Healthy$(NC)" || echo "$(RED)✗ Unhealthy$(NC)"
	@echo -n "Postgres: "
	@docker-compose exec -T postgres pg_isready -U happenai > /dev/null 2>&1 && echo "$(GREEN)✓ Healthy$(NC)" || echo "$(RED)✗ Unhealthy$(NC)"

urls: ## Show service URLs
	@echo "$(BLUE)╔════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Service URLs                          ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "  Frontend:    $(GREEN)http://localhost:3000$(NC)"
	@echo "  Backend API: $(GREEN)http://localhost:8000$(NC)"
	@echo "  API Docs:    $(GREEN)http://localhost:8000/docs$(NC)"
	@echo "  Qdrant UI:   $(GREEN)http://localhost:6333/dashboard$(NC)"
	@echo ""

install: ## Install dependencies
	@echo "$(GREEN)▶ Installing backend dependencies...$(NC)"
	@docker-compose exec backend pip install -r requirements.txt -r requirements-dev.txt
	@echo "$(GREEN)▶ Installing frontend dependencies...$(NC)"
	@docker-compose exec frontend npm install

backup-db: ## Backup database
	@echo "$(GREEN)▶ Creating database backup...$(NC)"
	@mkdir -p backups
	@docker-compose exec -T postgres pg_dump -U happenai happenai > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "$(GREEN)✓ Backup created in backups/$(NC)"

restore-db: ## Restore database from backup (usage: make restore-db FILE=backup.sql)
	@echo "$(YELLOW)▶ Restoring database from $(FILE)...$(NC)"
	@docker-compose exec -T postgres psql -U happenai happenai < $(FILE)
	@echo "$(GREEN)✓ Database restored$(NC)"

# ==============================================================================
# CI/CD
# ==============================================================================

ci-test: ## Run tests in CI mode
	@docker-compose exec -T backend pytest tests/ -v --cov=app --cov-report=xml

ci-lint: ## Run linters in CI mode
	@docker-compose exec -T backend flake8 app/
	@docker-compose exec -T backend black --check app/
	@docker-compose exec -T backend isort --check app/
	@docker-compose exec -T frontend npm run lint

# ==============================================================================
# Production Build
# ==============================================================================

build-prod: ## Build production images
	@echo "$(GREEN)▶ Building production images...$(NC)"
	@docker build -t happenai-backend:latest -f backend/Dockerfile backend/
	@docker build -t happenai-frontend:latest -f frontend/Dockerfile frontend/

tag-prod: ## Tag images for production (usage: make tag-prod VERSION=1.0.0)
	@echo "$(GREEN)▶ Tagging images with version $(VERSION)...$(NC)"
	@docker tag happenai-backend:latest happenai-backend:$(VERSION)
	@docker tag happenai-frontend:latest happenai-frontend:$(VERSION)
