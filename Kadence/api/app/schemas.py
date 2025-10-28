from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from .models import UserRole

# Schemas for User data
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: UserRole = UserRole.EXPLORER

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None

class UserMeUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None

class UserInDB(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True

class User(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: UserRole
    groups: List['Group'] = []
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
 
# Schemas for story submission
class StoryCreateRequest(BaseModel):
    text: str

class StoryTextUpdate(BaseModel):
    text: str

class ReadabilityScores(BaseModel):
    flesch_kincaid_grade: float
    flesch_reading_ease: float
    gunning_fog_index: float
    automated_readability_index: float
    smog_grade_level: float
    coleman_liau_index: float

class StoryResponse(BaseModel):
    scores: ReadabilityScores
    message: str

class QuestionBase(BaseModel):
    question_text: str
    edel_lock: bool = False
    # These fields are optional to support both short-answer and multiple-choice
    choices: Optional[List[str]] = None
    correct_answer_index: Optional[int] = None

class QuestionUpdate(BaseModel):
    question_text: Optional[str] = None
    choices: Optional[List[str]] = None
    correct_answer_index: Optional[int] = None

class Question(QuestionBase):
    id: int
    edel_lock: bool
    question_type: str
    created_at: datetime
    stories_id: int

    class Config:
        orm_mode = True

class StoryDetail(BaseModel):
    id: int
    text_content: str
    is_public: bool
    submission_date: datetime
    flesch_kincaid_grade: Optional[float]
    flesch_reading_ease: Optional[float]
    gunning_fog_index: Optional[float]
    automated_readability_index: Optional[float]
    smog_grade_level: Optional[float]
    coleman_liau_index: Optional[float]
    questions: List[Question] = []
    groups: List['Group'] = []
    shared_via_groups: Optional[List['Group']] = None # For returning which groups a story is shared through

    class Config:
        orm_mode = True


# Schemas for Assessment Answers
class AssessmentAnswerBase(BaseModel):
    question_id: int
    answer_text: Optional[str] = None
    selected_choice_index: Optional[int] = None

class AssessmentAnswerCreate(AssessmentAnswerBase):
    pass

class AssessmentAnswer(AssessmentAnswerBase):
    id: int
    is_correct: Optional[bool] = None
    assessment_id: int

    class Config:
        orm_mode = True

# Schemas for Assessments
class AssessmentBase(BaseModel):
    story_id: int

class AssessmentCreate(AssessmentBase):
    pass

class AssessmentSubmit(BaseModel):
    answers: List[AssessmentAnswerCreate]

class Assessment(AssessmentBase):
    id: int
    explorer_id: int
    score: Optional[float] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    answers: List[AssessmentAnswer] = []
    explorer: User
    reviews: List['AssessmentReview'] = []

    class Config:
        orm_mode = True

class AssessmentDetail(Assessment):
    """
    A more detailed view of an assessment, which could include
    the story and explorer details if needed in the future.
    For now, it's the same as the base Assessment schema.
    """
    # story: StoryDetail # Example of nesting
    pass

class AssessmentAnswerWithQuestion(AssessmentAnswer):
    """
    Extends AssessmentAnswer to include the full Question object.
    """
    question: Question

    class Config:
        orm_mode = True

class AssessmentWithAnswersAndQuestions(Assessment):
    """
    Extends Assessment to include answers with their corresponding questions.
    """
    answers: List[AssessmentAnswerWithQuestion] = []


# Schemas for AssessmentAnswerScore
class AssessmentAnswerScoreBase(BaseModel):
    score_value: Optional[float] = None
    score_max: Optional[float] = None
    score_comments: Optional[str] = None

class AssessmentAnswerScoreCreate(AssessmentAnswerScoreBase):
    assessment_answer_id: int

class AssessmentAnswerScoreUpdate(AssessmentAnswerScoreBase):
    pass

class AssessmentAnswerScore(AssessmentAnswerScoreBase):
    id: int
    assessment_review_id: int
    assessment_answer_id: int

    class Config:
        orm_mode = True

# Schemas for AssessmentReview
class AssessmentReviewBase(BaseModel):
    assessment_id: int

class AssessmentReviewCreate(AssessmentReviewBase):
    review_text: Optional[str] = None

class AssessmentReviewUpdate(BaseModel):
    is_pending: Optional[bool] = None
    review_text: Optional[str] = None
    completed_at: Optional[datetime] = None

class AssessmentReview(AssessmentReviewBase):
    id: int
    is_pending: bool
    review_text: Optional[str] = None
    scores: List[AssessmentAnswerScore] = []

    completed_at: Optional[datetime] = None
    class Config:
        orm_mode = True

class AssessmentReviewDetail(AssessmentReview):
    """
    A detailed view of a review, including the full assessment context.
    """
    assessment: AssessmentWithAnswersAndQuestions
    class Config:
        orm_mode = True

class StoryReviewDetail(BaseModel):
    review_id: int
    assessment_id: int
    is_pending: bool
    story_id: int
    story_text: str
    explorer_username: str
    explorer_id: int
    completed_at: Optional[datetime]
    class Config:
        orm_mode = True

# Schemas for AI Endpoints
class AIEndpointBase(BaseModel):
    name: str
    host: str
    port: int
    api_endpoint: str
    model: str
    api_key: Optional[str] = None
    is_default: bool = False
    additional_data: Optional[dict] = None

class AIEndpointCreate(AIEndpointBase):
    pass

class AIEndpointUpdate(BaseModel):
    name: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    api_endpoint: Optional[str] = None
    model: Optional[str] = None
    api_key: Optional[str] = None
    is_default: Optional[bool] = None
    additional_data: Optional[dict] = None


class AIEndpoint(AIEndpointBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True

class AIProviderUserAssignment(BaseModel):
    user_id: int
    endpoint_id: int

# Schemas for AI Service Sampler
class AISamplerRequest(BaseModel):
    text: str
    provider_id: Optional[int] = None

# Schemas for Groups
class GroupBase(BaseModel):
    name: str
    description: Optional[str] = None

class GroupCreate(GroupBase):
    pass

class GroupUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

class GroupUserManagement(BaseModel):
    user_ids: List[int]

class StoryGroupManagement(BaseModel):
    group_ids: List[int]

class Group(GroupBase):
    id: int
    owner_id: int
    owner: User

    class Config:
        orm_mode = True
