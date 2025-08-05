.PHONY: help setup start stop restart logs clean build test format lint

# Default target
help:
	@echo "Agentic RAG System - Available Commands:"
	@echo ""
	@echo "  setup    - Initial setup and start services"
	@echo "  start    - Start all services"
	@echo "  stop     - Stop all services"
	@echo "  restart  - Restart all services"
	@echo "  logs     - View application logs"
	@echo "  clean    - Stop and remove all containers and volumes"
	@echo "  build    - Rebuild all containers"
	@echo "  test     - Run tests"
	@echo "  format   - Format code with black and isort"
	@echo "  lint     - Lint code with flake8"

# Initial setup
setup:
	@echo "🚀 Setting up Agentic RAG System..."
	@./scripts/setup.sh

# Start services
start:
	@echo "🐳 Starting services..."
	docker-compose up -d

# Stop services
stop:
	@echo "🛑 Stopping services..."
	docker-compose down

# Restart services
restart: stop start

# View logs
logs:
	@echo "📊 Viewing logs..."
	docker-compose logs -f app

# Clean everything
clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	docker system prune -f

# Rebuild containers
build:
	@echo "🔨 Rebuilding containers..."
	docker-compose build --no-cache

# Run tests
test:
	@echo "🧪 Running tests..."
	poetry run pytest

# Format code
format:
	@echo "🎨 Formatting code..."
	poetry run black backend/
	poetry run isort backend/

# Lint code
lint:
	@echo "🔍 Linting code..."
	poetry run flake8 backend/

# Install dependencies (for local development)
install:
	@echo "📦 Installing dependencies..."
	poetry install

# Run locally (without Docker)
run-local:
	@echo "🏃 Running locally..."
	poetry run uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000 