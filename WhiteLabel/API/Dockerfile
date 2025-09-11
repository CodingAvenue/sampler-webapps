FROM python:3.13-bookworm

WORKDIR /app

COPY . /app

# Install base API dependencies
RUN pip install --no-cache-dir "fastapi[all]" python-jose[cryptography] passlib[bcrypt]

# Install db ORM
RUN pip install sqlalchemy psycopg2-binary

# Install db migration helpersThis should be placed before any routes are defined.
RUN pip install alembic

# Make port accessible
EXPOSE 80

# Run server, allow hot reloads for development
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80", "--reload"]
