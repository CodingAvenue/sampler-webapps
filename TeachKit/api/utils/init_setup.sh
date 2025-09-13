#!/bin/bash

# This script automates the initial setup of the application by:
# 1. Running database migrations to set up the schema.
# 2. Creating an initial admin user.
#
# It can be run with arguments to specify admin credentials, otherwise it uses defaults.
# Usage: ./init_setup.sh [username] [email] [password]

# Exit immediately if a command exits with a non-zero status.
set -e

# Default admin credentials
DEFAULT_USERNAME="admin"
DEFAULT_EMAIL="admin@example.com"
DEFAULT_PASSWORD="changeme"

# Use provided arguments or fall back to defaults
ADMIN_USERNAME=${1:-$DEFAULT_USERNAME}
ADMIN_EMAIL=${2:-$DEFAULT_EMAIL}
ADMIN_PASSWORD=${3:-$DEFAULT_PASSWORD}

# --- 1. Run database migrations ---
echo "Running database migrations..."
alembic upgrade head
echo "Database migrations completed."

# --- 2. Create admin user ---
echo "Creating admin user (Username: $ADMIN_USERNAME)..."
python utils/create_admin_user.py --username "$ADMIN_USERNAME" --email "$ADMIN_EMAIL" --password "$ADMIN_PASSWORD"

echo "Initial setup completed successfully."