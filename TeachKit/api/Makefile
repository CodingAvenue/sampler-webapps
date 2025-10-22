.PHONY: all build up upd dropdown stop logs run-cmd clean bash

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

# Build and start all services, host hostname is now "localhost", adjust accordingly
up-hn:
	docker-compose -f docker-compose-hostnet.yml up 

# Build and start all services in detached mode
upd:
	docker-compose up -d

# Stop and remove all services
dropdown:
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

# Bash to 'api' container
bash:
	docker-compose exec api /bin/bash

# Clean up all stopped containers and unused images
clean:
	docker-compose down --rmi all --volumes --remove-orphans
	docker-compose rm -f -s -v
	docker system prune -a --volumes -f

# Access the psql shell in the database container
psql-readability:
	docker-compose exec db psql -U readability_user -d readability_db

# Run initial setup: migrations and admin user creation
# Usage: make init-setup [user=<username>] [email=<email>] [pass=<password>]
user ?= admin
email ?= admin@example.com
pass ?= changeme

init-setup:
	docker-compose exec api /bin/bash utils/init_setup.sh $(user) $(email) $(pass)
