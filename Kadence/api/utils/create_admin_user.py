import argparse
import sys
import os

# Add the parent directory to the Python path to allow importing 'app'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import SessionLocal, engine
from app.models import User, UserRole, AIEndpoint, Base
from app.auth import get_password_hash

def create_admin_user(username, email, password):
    """
    Creates an admin user in the database.
    This script is intended to be run from the command line.
    """
    db = SessionLocal()
    
    # Ensure all tables are created if they don't exist (useful for initial setup)
    Base.metadata.create_all(bind=engine)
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

        # --- Create Default AI Provider Record ---
        ai_provider_name = "Default AI Provider"
        #ai_provider_host = "host.docker.internal" # docker network mode: bridge, e.g. Docker Desktop
        ai_provider_host = "localhost" # network_mode: host, e.g. docker cli in arch f#@k$!!!
        ai_provider_port = 11434
        ai_provider_api_endpoint = "/api/generate"
        ai_provider_model = "llama3.2:3b"
        ai_provider_is_default = True
        ai_provider_additional_data = {}

        if db.query(AIEndpoint).filter(AIEndpoint.name == ai_provider_name).first():
            print(f"Info: AI Endpoint '{ai_provider_name}' already exists. Skipping creation.")
        else:
            # If this new endpoint is default, ensure it's the only one.
            if ai_provider_is_default:
                current_default = db.query(AIEndpoint).filter(AIEndpoint.is_default == True).first()
                if current_default:
                    current_default.is_default = False
                    db.add(current_default)

            default_ai_endpoint = AIEndpoint(
                name=ai_provider_name,
                host=ai_provider_host,
                port=ai_provider_port,
                api_endpoint=ai_provider_api_endpoint,
                model=ai_provider_model,
                is_default=ai_provider_is_default,
                additional_data=ai_provider_additional_data
            )
            db.add(default_ai_endpoint)
            db.commit()
            db.refresh(default_ai_endpoint)
            print(f"Success: Default AI Endpoint '{default_ai_endpoint.name}' created.")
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
