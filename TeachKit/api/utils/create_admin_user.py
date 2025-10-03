import argparse
import sys
import os

# Add the parent directory to the Python path to allow importing 'app'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import SessionLocal
from app.models import User, UserRole
from app.auth import get_password_hash

def create_admin_user(username, email, password):
    """
    Creates an admin user in the database.
    This script is intended to be run from the command line.
    """
    db = SessionLocal()
    try:
        # Check if the admin user already exists
        if db.query(User).filter(User.username == username).first():
            print(f"Error: User '{username}' already exists. No action taken.")
            return

        # Hash the password and create the new user
        hashed_password = get_password_hash(password)
        admin_user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=UserRole.ADMINISTRATOR
        )

        # Add and commit the new user to the database
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        print(f"Success: Admin user '{admin_user.username}' created.")
    except Exception as e:
        db.rollback()
        print(f"An error occurred: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a new admin user for the FastAPI app.")
    parser.add_argument("--username", required=True, help="The username for the new admin user.")
    parser.add_argument("--email", required=True, help="The email for the new admin user.")
    parser.add_argument("--password", required=True, help="The password for the new admin user.")
    
    args = parser.parse_args()
    create_admin_user(args.username, args.email, args.password)
