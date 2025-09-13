from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# Schemas for User data
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    is_admin: Optional[bool] = None

class UserInDB(UserBase):
    id: int
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True

# Schemas for authentication
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

# Schemas for readability score submission
class TextSubmissionRequest(BaseModel):
    text: str

class ReadabilityScores(BaseModel):
    flesch_kincaid_grade: float
    flesch_reading_ease: float
    gunning_fog_index: float
    automated_readability_index: float
    smog_grade_level: float
    coleman_liau_index: float

class TextSubmissionResponse(BaseModel):
    scores: ReadabilityScores
    message: str
