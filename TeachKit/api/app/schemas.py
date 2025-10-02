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

class QuestionBase(BaseModel):
    question_text: str
    edel_lock: bool = False
    # These fields are optional to support both short-answer and multiple-choice
    choices: Optional[List[str]] = None
    correct_answer_index: Optional[int] = None

class Question(QuestionBase):
    id: int
    edel_lock: bool

    created_at: datetime
    text_submission_id: int

    class Config:
        orm_mode = True

class TextSubmissionDetail(BaseModel):
    id: int
    text_content: str
    submission_date: datetime
    flesch_kincaid_grade: Optional[float]
    flesch_reading_ease: Optional[float]
    gunning_fog_index: Optional[float]
    automated_readability_index: Optional[float]
    smog_grade_level: Optional[float]
    coleman_liau_index: Optional[float]
    questions: List[Question] = []

    class Config:
        orm_mode = True
