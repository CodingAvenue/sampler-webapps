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
from app.database import SessionLocal              # For DB session
from app.models import User as UserModel           # Your SQLAlchemy User model
from app.schemas import UserRole                   # Import UserRole enum
from app.user_auth import pwd_context              # For password hashing

# --- Super Admin User Configuration (from env vars for flexibility) ---
# It's highly recommended to use environment variables for sensitive data.
SUPER_ADMIN_USERNAME = os.getenv("INITIAL_SUPER_ADMIN_USERNAME", "superadmin") # Default to 'superadmin'
SUPER_ADMIN_EMAIL = os.getenv("INITIAL_SUPER_ADMIN_EMAIL", "superadmin@example.com")
SUPER_ADMIN_PASSWORD = os.getenv("INITIAL_SUPER_ADMIN_PASSWORD", "superchangeme") # PLEASE CHANGE THIS!
SUPER_ADMIN_FULL_NAME = "Super Administrator"

def _create_user(db: Session, username: str, email: str, password: str, full_name: str, role: UserRole, disabled: bool = False):
    """
    Helper function to create a single user if they don't already exist.
    Handles hashing password, adding to session, committing, and error handling.
    """
    try:
        # Check if the user already exists by username or email
        existing_user = db.query(UserModel).filter(
            (UserModel.username == username) | (UserModel.email == email)
        ).first()

        if existing_user:
            print(f"User '{username}' or email '{email}' already exists. Skipping creation.")
            return

        # Hash the password
        hashed_password = pwd_context.hash(password)

        # Create new user instance
        new_user = UserModel(
            username=username,
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            disabled=disabled,
            role=role
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        print(f"User '{username}' created successfully with ID: {new_user.id} and Role: {role.value}")

    except IntegrityError:
        db.rollback()
        print(f"Integrity error for user '{username}' or email '{email}'. Might be a race condition or unique constraint violation. Rolled back.")
    except Exception as e:
        db.rollback()
        print(f"An error occurred while creating user '{username}': {e}. Rolled back.")

def seed_initial_users():
    """
    Creates initial users in the database with specified roles:
    - One Super Admin user.
    - Two Admin users.
    - Three standard Users.
    Users are only created if they don't already exist (checked by username or email).
    """
    db: Session = SessionLocal()
    try:
        # 1. Create Super Admin User
        print(f"\n--- Attempting to create Super Admin: {SUPER_ADMIN_USERNAME} ---")
        _create_user(
            db=db,
            username=SUPER_ADMIN_USERNAME,
            email=SUPER_ADMIN_EMAIL,
            password=SUPER_ADMIN_PASSWORD,
            full_name=SUPER_ADMIN_FULL_NAME,
            role=UserRole.SUPER_ADMIN,
            disabled=False
        )

        # 2. Define and Create Admin Users
        print("\n--- Attempting to create Admin Users (Role: Admin) ---")
        admin_users_data = [
            {"username": "adminuser1", "email": "admin1@example.com", "password": "adminpass1", "full_name": "Admin User One"},
            {"username": "adminuser2", "email": "admin2@example.com", "password": "adminpass2", "full_name": "Admin User Two"},
        ]
        for user_data in admin_users_data:
            _create_user(db=db, role=UserRole.ADMIN, disabled=False, **user_data)

        # 3. Define and Create Standard Users
        print("\n--- Attempting to create Standard Users (Role: User) ---")
        standard_users_data = [
            {"username": "testuser1", "email": "user1@example.com", "password": "userpass1", "full_name": "Standard User One"},
            {"username": "testuser2", "email": "user2@example.com", "password": "userpass2", "full_name": "Standard User Two"},
            {"username": "testuser3", "email": "user3@example.com", "password": "userpass3", "full_name": "Standard User Three"},
        ]
        for user_data in standard_users_data:
            _create_user(db=db, role=UserRole.USER, disabled=False, **user_data)

    except Exception as e: # Catch-all for unexpected errors like DB connection issues
        print(f"A general error occurred during the user seeding process: {e}")
    finally:
        if db.is_active:
            db.close()
        print("\nInitial user seeding process finished.")

if __name__ == "__main__":
    print("Starting initial user seeding script...")
    # Note: Ensure your database tables are created by Alembic migrations before running this.
    seed_initial_users()