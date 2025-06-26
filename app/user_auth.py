from fastapi import Depends, HTTPException, status, Request
# BaseModel import removed as it's no longer directly used here; schemas handle Pydantic models.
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
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Security and Authentication Functions ---

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against a hashed one."""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Creates a JWT access token."""
    to_encode = data.copy()
    if expires_delta is not None:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Use configured expiration time if not provided
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_user_from_db(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(
        models.User.username == username,
        models.User.deleted_at.is_(None)
    ).first()

# This is the primary get_current_user function, now solely using the database.
async def get_current_user(
    request: Request, db: Session = Depends(get_db) # Inject DB session
) -> schemas.User: # Returns a Pydantic model from schemas.py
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

async def get_current_active_user(
    current_user: Annotated[schemas.User, Depends(get_current_user)] # Uses schemas.User
) -> schemas.User: # Returns schemas.User
    """
    Dependency to get the current *active* user.
    Relies on get_current_user to fetch the user.
    """
    if current_user.disabled:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")
    return current_user