.PHONY: all build up upd down stop logs run-cmd clean

# Docker Makefile for FastAPI project
# Use make commands to manage your Docker containers
# The name of your Docker Compose project
PROJECT_NAME := readability-api

# Default target
all: up

# Build all services without starting them
build:
	docker-compose build

# Build and start all services
up:
	docker-compose up

# Build and start all services in detached mode
upd:
	docker-compose up -d

# Stop and remove all services
down:
	docker-compose down

# Stop all services
stop:
	docker-compose stop

# View logs for all services
logs:
	docker-compose logs -f

# Run a command inside the 'api' container
# Example: make run-cmd cmd="alembic upgrade head"
run-cmd:
	docker-compose exec api $(cmd)

# Clean up all stopped containers and unused images
clean:
	docker-compose down --rmi all --volumes --remove-orphans
	docker-compose rm -f -s -v
	docker-compose system prune -a --volumes -f