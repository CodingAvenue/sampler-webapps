import enum
from sqlalchemy import Boolean, Column, Integer, String, DateTime, Text, Float, ForeignKey, JSON, Enum, Table
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from .database import Base

# Enum for user roles
class UserRole(str, enum.Enum):
    ADMINISTRATOR = "administrator"
    CREATOR = "creator"
    EXPLORER = "explorer"

# Association table for the many-to-many relationship between users and AI endpoints
user_ai_endpoint_association = Table(
    'user_ai_endpoints', Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('ai_endpoint_id', Integer, ForeignKey('ai_endpoints.id'), primary_key=True)
)

# Association table for the many-to-many relationship between users and groups
user_group_association = Table(
    'user_groups', Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('group_id', Integer, ForeignKey('groups.id'), primary_key=True)
)

# Association table for the many-to-many relationship between stories and groups
story_group_association = Table(
    'story_groups', Base.metadata,
    Column('story_id', Integer, ForeignKey('stories.id'), primary_key=True),
    Column('group_id', Integer, ForeignKey('groups.id'), primary_key=True)
)

# This is the User model, representing a user in the database
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EXPLORER)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Self-referential relationship to track who created whom
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    creator = relationship("User", remote_side=[id], back_populates="created_users")
    created_users = relationship("User", back_populates="creator", cascade="all, delete-orphan")
    
    # Relationship to Story. 'back_populates' links the relationship in both directions.
    stories = relationship("Story", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="explorer", cascade="all, delete-orphan")
    ai_endpoints = relationship("AIEndpoint", secondary=user_ai_endpoint_association, back_populates="users")
    groups = relationship("Group", secondary=user_group_association, back_populates="users")
    owned_groups = relationship("Group", back_populates="owner", cascade="all, delete-orphan")

# This is the Story model to store text content and readability scores
class Story(Base):
    __tablename__ = "stories"

    id = Column(Integer, primary_key=True)
    text_content = Column(Text, nullable=False)
    is_public = Column(Boolean, default=False, nullable=False)
    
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
    user = relationship("User", back_populates="stories")

    # Relationship to Question. When a story is deleted, its questions are also deleted.
    questions = relationship("Question", back_populates="story", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="story", cascade="all, delete-orphan")
    groups = relationship("Group", secondary=story_group_association, back_populates="stories")

# This is the Group model for grouping users
class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="owned_groups")
    users = relationship("User", secondary=user_group_association, back_populates="groups")
    stories = relationship("Story", secondary=story_group_association, back_populates="groups")

# This is the Question model to store generated questions for a text submission
class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Text, nullable=False)

    # New fields for multiple choice questions
    choices = Column(JSON, nullable=True)  # Stores a list of strings for choices
    correct_answer_index = Column(Integer, nullable=True)  # Stores the index of the correct choice
    edel_lock = Column(Boolean, default=False, nullable=False) # Locks/Unlocks question from edits/deletes

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Foreign Key to link to the Story model
    stories_id = Column(Integer, ForeignKey("stories.id"), nullable=False)

    # Relationship to Story
    story = relationship("Story", back_populates="questions")

    # Relationship to AssessmentAnswer
    assessment_answers = relationship("AssessmentAnswer", back_populates="question", cascade="all, delete-orphan")

# This is the Assessment model, representing an explorer's attempt at a story's questions
class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True)
    score = Column(Float, nullable=True)  # Overall score for the assessment
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Foreign Keys
    explorer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    story_id = Column(Integer, ForeignKey("stories.id"), nullable=False)

    # Relationships
    explorer = relationship("User", back_populates="assessments")
    story = relationship("Story", back_populates="assessments")
    answers = relationship("AssessmentAnswer", back_populates="assessment", cascade="all, delete-orphan")
    reviews = relationship("AssessmentReview", back_populates="assessment", cascade="all, delete-orphan")

# This is the AssessmentAnswer model, storing an explorer's answer to a question
class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True)
    answer_text = Column(Text, nullable=True)  # For short-answer questions
    selected_choice_index = Column(Integer, nullable=True)  # For multiple-choice questions
    is_correct = Column(Boolean, nullable=True)  # Null if not graded, True/False otherwise

    # Foreign Keys
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)

    # Relationships
    assessment = relationship("Assessment", back_populates="answers")
    question = relationship("Question", back_populates="assessment_answers")
    scores = relationship("AssessmentAnswerScore", back_populates="answer", cascade="all, delete-orphan")

# This is the AssessmentReview model for manual review of assessments
class AssessmentReview(Base):
    __tablename__ = "assessment_reviews"

    id = Column(Integer, primary_key=True)
    is_pending = Column(Boolean, nullable=False, default=True)
    review_text = Column(Text, nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Foreign Keys
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)

    # Relationships
    assessment = relationship("Assessment", back_populates="reviews")
    scores = relationship("AssessmentAnswerScore", back_populates="review", cascade="all, delete-orphan")

# This is the AssessmentAnswerScore model for scoring individual answers during a review
class AssessmentAnswerScore(Base):
    __tablename__ = "assessment_answer_scores"

    id = Column(Integer, primary_key=True)
    score_value = Column(Float, nullable=True)
    score_max = Column(Float, nullable=True)
    score_comments = Column(Text, nullable=True)

    # Foreign Keys
    assessment_review_id = Column(Integer, ForeignKey("assessment_reviews.id"), nullable=False)
    assessment_answer_id = Column(Integer, ForeignKey("assessment_answers.id"), nullable=False)

    # Relationships
    review = relationship("AssessmentReview", back_populates="scores")
    answer = relationship("AssessmentAnswer", back_populates="scores")

# This is the AI Endpoint model to store connection details for AI web services
class AIEndpoint(Base):
    __tablename__ = "ai_endpoints"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    host = Column(String, nullable=False)
    port = Column(Integer, nullable=False)
    api_endpoint = Column(String, nullable=False)
    model = Column(String, nullable=False)
    api_key = Column(String, nullable=True) # For API keys, etc.
    is_default = Column(Boolean, default=False, nullable=False)
    additional_data = Column(JSONB, nullable=True) # For any extra configuration
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to User (many-to-many)
    users = relationship("User", secondary=user_ai_endpoint_association, back_populates="ai_endpoints")
