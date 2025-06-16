from fastapi import Depends, HTTPException, status, Request
from pydantic import BaseModel
from typing import Optional, Annotated

from datetime import timedelta, datetime, timezone
from passlib.context import CryptContext
from jose import JWTError, jwt

from sqlalchemy.orm import Session
from . import models, schemas # Assuming you have Pydantic schemas in schemas.py
from .database import get_db # Import the dependency

# --- Configuration ---
# WARNING: In a real application, this should be loaded from a secure
# configuration file or environment variables.
SECRET_KEY = "super-secret-key-that-is-long-and-random"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
ACCESS_TOKEN_COOKIE_NAME = "access_token"

# --- Password Hashing ---
# Create a context for password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Pydantic Models ---
class User(BaseModel):
    """User model for API responses (without password)."""
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None

class UserInDB(User):
    """User model representing data stored in the database (with hashed password)."""
    hashed_password: str

class Token(BaseModel):
    """Token model for API responses."""
    access_token: str
    token_type: str

class TokenData(BaseModel):
    """Data model for the contents of the JWT."""
    username: str | None = None

# --- Database (In-Memory) ---
# For demonstration purposes, we use an in-memory dictionary.
# In a real application, you would use a proper database (e.g., PostgreSQL, MySQL)
# with a table for users.
fake_users_db = {
    "john.doe": {
        "username": "john.doe",
        "full_name": "John Doe",
        "email": "johndoe@example.com",
        "hashed_password": pwd_context.hash("secretpassword"), # Hashed password for 'secretpassword'
        "disabled": False,
    }
}

# --- Security and Authentication Functions ---

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against a hashed one."""
    return pwd_context.verify(plain_password, hashed_password)

def get_user(db, username: str) -> Optional[UserInDB]:
    """Retrieves a user from the 'database' by username."""
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)
    return None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Creates a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Default expiration time if not provided
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(request: Request) -> User:
    """
    Dependency to get the current user from the JWT in the cookie.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token = request.cookies.get(ACCESS_TOKEN_COOKIE_NAME)
    if token is None:
        raise credentials_exception

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception

    user = get_user(fake_users_db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return User(**user.model_dump()) # Return User model, not UserInDB

async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Dependency to get the current *active* user.
    """
    if current_user.disabled:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user

def get_user_from_db(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()

async def get_current_user(
    request: Request, db: Session = Depends(get_db) # Inject DB session
) -> schemas.User: # Assuming schemas.User is your Pydantic model for API response
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token = request.cookies.get(ACCESS_TOKEN_COOKIE_NAME)
    if token is None:
        raise credentials_exception

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        # token_data = TokenData(username=username) # No longer need TokenData if username is directly used
    except JWTError:
        raise credentials_exception

    user = get_user_from_db(db, username=username) # Use the new DB function
    if user is None:
        raise credentials_exception
    # Convert ORM model to Pydantic model for response
    return schemas.User.model_validate(user)