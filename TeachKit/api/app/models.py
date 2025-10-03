import enum
from sqlalchemy import Boolean, Column, Integer, String, DateTime, Text, Float, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

# Enum for user roles
class UserRole(str, enum.Enum):
    ADMINISTRATOR = "administrator"
    CREATOR = "creator"
    EXPLORER = "explorer"

# This is the User model, representing a user in the database
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EXPLORER)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship to TextSubmission. 'back_populates' links the relationship in both directions.
    submissions = relationship("TextSubmission", back_populates="user", cascade="all, delete-orphan")

# This is the Text Submission model to store readability scores
class TextSubmission(Base):
    __tablename__ = "text_submissions"

    id = Column(Integer, primary_key=True, index=True)
    text_content = Column(Text, nullable=False)
    
    # Readability scores
    flesch_kincaid_grade = Column(Float, nullable=True)
    flesch_reading_ease = Column(Float, nullable=True)
    gunning_fog_index = Column(Float, nullable=True)
    automated_readability_index = Column(Float, nullable=True)
    smog_grade_level = Column(Float, nullable=True)
    coleman_liau_index = Column(Float, nullable=True)
    
    submission_date = Column(DateTime(timezone=True), server_default=func.now())
    
    # Foreign Key to link to the User model
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationship to User. 'back_populates' links the relationship in both directions.
    user = relationship("User", back_populates="submissions")

    # Relationship to Question. When a submission is deleted, its questions are also deleted.
    questions = relationship("Question", back_populates="submission", cascade="all, delete-orphan")

# This is the Question model to store generated questions for a text submission
class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)

    # New fields for multiple choice questions
    choices = Column(JSON, nullable=True)  # Stores a list of strings for choices
    correct_answer_index = Column(Integer, nullable=True)  # Stores the index of the correct choice
    edel_lock = Column(Boolean, default=False, nullable=False) # Locks/Unlocks question from edits/deletes

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Foreign Key to link to the TextSubmission model
    text_submission_id = Column(Integer, ForeignKey("text_submissions.id"), nullable=False)

    # Relationship to TextSubmission
    submission = relationship("TextSubmission", back_populates="questions")
