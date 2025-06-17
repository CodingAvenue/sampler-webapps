from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# --- Database Configuration ---
# It's good practice to load these from environment variables or a config file
# For simplicity here, we're defining them directly, but with placeholders
# for environment variable lookup as a best practice.

DB_USER = os.getenv("POSTGRES_USER", "snkpk")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "dbpassW7z1P4qX")
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "snkpkdb")

# PostgreSQL connection URL
# Format: postgresql://user:password@host:port/dbname
SQLALCHEMY_DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Create the SQLAlchemy engine
# The engine is the starting point for any SQLAlchemy application.
# It's a global object that manages database connections.
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Create a SessionLocal class
# Each instance of SessionLocal will be a database session.
# The session is the primary interface for all database operations.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create a Base class for declarative models
# Your ORM models will inherit from this class.
Base = declarative_base()

# --- Dependency for FastAPI ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
