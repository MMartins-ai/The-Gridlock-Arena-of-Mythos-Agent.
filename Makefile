.PHONY: install dev test lint format coverage run migrate secrets-check

# Install all dependencies
install:
	uv pip install -e ".[dev]"

# Alias for install
dev: install

# Run all tests
test:
	pytest

# Run tests with coverage report
coverage:
	pytest --cov=app --cov-report=term-missing --cov-report=html

# Lint with ruff
lint:
	ruff check .

# Auto-fix linting issues
format:
	ruff check --fix .
	ruff format .

# Run database migrations
migrate:
	alembic upgrade head

# Start development server
run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start with Docker Compose
docker-up:
	docker compose up -d

# Stop Docker Compose services
docker-down:
	docker compose down

# Show API docs
docs:
	@echo "Open http://localhost:8000/docs"

# Scan for hardcoded secrets/credentials
secrets-check:
	@echo "Scanning app/ for potential hardcoded secrets..."
	@grep -rn "SECRET\|PASSWORD\|TOKEN" app/ || true
