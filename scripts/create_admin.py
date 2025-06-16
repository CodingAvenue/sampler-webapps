import os
import sys
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

# --- Path Setup ---
# Add the project root to sys.path to allow imports from the 'app' directory.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# --- Application Imports ---
# Import necessary components from your application
from app.database import SessionLocal, engine, Base # For DB session and potentially table creation
from app.models import User as UserModel           # Your SQLAlchemy User model
from app.user_auth import pwd_context              # For password hashing

# --- Admin User Configuration ---
# It's highly recommended to use environment variables for sensitive data,
# especially for passwords, in real-world scenarios.
ADMIN_USERNAME = os.getenv("INITIAL_ADMIN_USERNAME", "admin")
ADMIN_EMAIL = os.getenv("INITIAL_ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.getenv("INITIAL_ADMIN_PASSWORD", "changeme") # PLEASE CHANGE THIS!
ADMIN_FULL_NAME = "Administrator"

def create_initial_user():
    """
    Creates an initial admin/test user in the database if it doesn't already exist.
    """
    db: Session = SessionLocal()
    try:
        # Check if the user already exists
        existing_user = db.query(UserModel).filter(
            (UserModel.username == ADMIN_USERNAME) | (UserModel.email == ADMIN_EMAIL)
        ).first()

        if existing_user:
            print(f"User '{ADMIN_USERNAME}' or email '{ADMIN_EMAIL}' already exists. Skipping creation.")
            return

        # Hash the password
        hashed_password = pwd_context.hash(ADMIN_PASSWORD)

        # Create new user instance
        new_user = UserModel(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            hashed_password=hashed_password,
            full_name=ADMIN_FULL_NAME,
            disabled=False  # Ensure the admin user is active
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        print(f"User '{ADMIN_USERNAME}' created successfully with ID: {new_user.id}")

    except IntegrityError:
        db.rollback()
        print(f"Integrity error: User '{ADMIN_USERNAME}' or email '{ADMIN_EMAIL}' might already exist (race condition or unique constraint).")
    except Exception as e:
        db.rollback()
        print(f"An error occurred during user creation: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Attempting to create initial admin/test user...")
    # Note: Ensure your database tables are created by Alembic migrations before running this.
    create_initial_user()