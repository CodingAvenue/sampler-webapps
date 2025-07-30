from pydantic import BaseModel, EmailStr
from typing import Optional
import enum
from datetime import datetime

# --- Role Enum ---
class UserRole(str, enum.Enum):
    """Enumeration for user roles."""
    SUPER_ADMIN = "Super Admin"
    ADMIN = "Admin"
    USER = "User"

# --- User Schemas ---

class UserBase(BaseModel):
    """
    Base Pydantic model for User, containing common attributes.
    """
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None
    role: UserRole = UserRole.USER  # Default role is User
    deleted_at: Optional[datetime] = None

class UserCreate(UserBase):
    """
    Pydantic model for creating a new user. Includes password.
    """
    password: str

class User(UserBase):
    """
    Pydantic model for representing a user in API responses (e.g., when reading user data).
    It includes the user ID and inherits other fields from UserBase.
    It does NOT include the password.
    """
    id: int

    class Config:
        from_attributes = True # Allows Pydantic to read data from ORM models

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None