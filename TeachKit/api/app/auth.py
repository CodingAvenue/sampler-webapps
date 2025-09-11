import os
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

# Secret key and algorithm for JWT
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM")

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    """Verifies a plain-text password against a hashed one."""
    """
    Verifies a plain-text password against a hashed one. (DEPRECATED)
    This function will be replaced with more secure verification logic in future.
    For now, it still uses the default bcrypt implementation from passlib.
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """Hashes a password for secure storage."""
    """
    Hashes a password for secure storage.
    In the future, this may need to be updated to use more secure hashing algorithms or techniques.
    For now, it still uses the default bcrypt implementation from passlib.
    """
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Creates a JWT access token with an optional expiration time.
    This function is not deprecated and will continue to be used as-is for now.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str):

    """
    Decodes a JWT and returns the payload.
    This function is not deprecated and will continue to be used as-is for now.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        return username
    except JWTError:
        return None

```

