# app/models.py
from sqlalchemy import Boolean, Column, Integer, String, Enum as DBEnum, DateTime
from .database import Base # Import Base from your database.py
from app.schemas import UserRole # Import the UserRole enum


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String, nullable=False)
    disabled = Column(Boolean, default=False)
    role = Column(DBEnum(UserRole), nullable=False, default=UserRole.USER)
    deleted_at = Column(DateTime, nullable=True, default=None)