import textstat
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Set, Dict, Any
from enum import Enum

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user
from ..services import ai_service


def _calculate_all_scores(text: str) -> dict:
    """Helper to calculate all readability scores and return them as a dictionary."""
    return {
        "flesch_kincaid_grade": textstat.flesch_kincaid_grade(text),
        "flesch_reading_ease": textstat.flesch_reading_ease(text),
        "gunning_fog_index": textstat.gunning_fog(text),
        "automated_readability_index": textstat.automated_readability_index(text),
        "smog_grade_level": textstat.smog_index(text),
        "coleman_liau_index": textstat.coleman_liau_index(text),
    }

# Pydantic model for the request body of question generation
from pydantic import BaseModel, Field, ValidationError

class QuestionType(str, Enum):
    SHORT_ANSWER = "short_answer"
    MULTIPLE_CHOICE = "multiple_choice"
class QuestionGenerationRequest(BaseModel):
    question_type: QuestionType = Field(default=QuestionType.SHORT_ANSWER, description="The type of questions to generate.")
    limit: int = Field(default=5, gt=0, le=10, description="The total number of questions desired after generation.")
    focus_words: Optional[List[str]] = Field(default=None, description="A list of words to focus the generated questions on.")
    grade_level: Optional[str] = Field(default=None, description="The desired reading grade level for the questions (e.g., '5th grade').")

router = APIRouter(
    prefix="/submissions",
    tags=["Submissions"],
)

def get_submission_for_user(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
) -> models.TextSubmission:
    """
    Dependency to get a submission and verify user access.
    """
    submission = db.query(models.TextSubmission).filter(
        models.TextSubmission.id == submission_id
    ).first()

    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    if submission.user_id != current_user.id and current_user.role != models.UserRole.ADMINISTRATOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource"
        )
    return submission

@router.post("/", response_model=schemas.TextSubmissionResponse, status_code=status.HTTP_201_CREATED)
def create_submission(
    text_request: schemas.TextSubmissionRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Calculates readability scores for a text and saves it as a new submission."""
    try:
        raw_scores = _calculate_all_scores(text_request.text)

        db_submission = models.TextSubmission(
            text_content=text_request.text,
            user_id=current_user.id,
            **raw_scores
        )
        db.add(db_submission)
        db.commit()
        db.refresh(db_submission)

        rounded_scores = {k: round(v, 2) for k, v in raw_scores.items()}

        return {
            "scores": rounded_scores,
            "message": f"All readability scores for your text have been saved as submission #{db_submission.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/", response_model=List[schemas.TextSubmissionDetail])
def get_my_submissions(current_user: models.User = Depends(get_current_user)):
    """Retrieves all text submissions for the currently authenticated user."""
    return current_user.submissions

@router.get("/{submission_id}", response_model=schemas.TextSubmissionDetail)
def get_submission(
    submission_id: int,
    submission: models.TextSubmission = Depends(get_submission_for_user)
):
    """Retrieves a specific text submission."""
    return submission

@router.delete("/{submission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_submission(
    submission_id: int,
    submission: models.TextSubmission = Depends(get_submission_for_user),
    db: Session = Depends(get_db)
):
    """Deletes a specific text submission for the current user or an admin."""
    db.delete(submission)
    db.commit()
    return

@router.get("/{submission_id}/questions", response_model=List[schemas.Question])
def get_questions_for_submission(
    submission: models.TextSubmission = Depends(get_submission_for_user)
):
    """Retrieves all questions for a specific text submission."""
    return submission.questions


@router.delete("/{submission_id}/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    submission_id: int,
    question_id: int,
    submission: models.TextSubmission = Depends(get_submission_for_user),
    db: Session = Depends(get_db)
):
    """Deletes a specific question from a submission."""
    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.stories_id == submission.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this submission")

    db.delete(question)
    db.commit()
    return

@router.patch("/{submission_id}/questions/{question_id}", response_model=schemas.Question)
def update_question(
    submission_id: int,
    question_id: int,
    question_update: schemas.QuestionUpdate,
    submission: models.TextSubmission = Depends(get_submission_for_user),
    db: Session = Depends(get_db)
):
    """
    Updates the details of a specific question (e.g., text, choices).
    A question cannot be edited if it is locked.
    """
    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.stories_id == submission.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this submission")

    if question.edel_lock:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot edit a locked question.")

    update_data = question_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(question, key, value)

    db.commit()
    db.refresh(question)
    return question

@router.patch("/{submission_id}/questions/{question_id}/lock", response_model=schemas.Question)
def lock_unlock_question(
    submission_id: int,
    question_id: int,
    submission: models.TextSubmission = Depends(get_submission_for_user),
    db: Session = Depends(get_db)
):
    """
    Toggles the lock status of a specific question.
    """
    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.stories_id == submission.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this submission")

    question.edel_lock = not question.edel_lock
    db.commit()
    db.refresh(question)
    return question

@router.post("/{submission_id}/questions", response_model=List[schemas.Question], status_code=status.HTTP_201_CREATED)
async def create_questions_for_submission(
    submission_id: int,
    request_body: QuestionGenerationRequest, # Now accepting a Pydantic model for the body
    submission: models.TextSubmission = Depends(get_submission_for_user),
    db: Session = Depends(get_db)
):
    """
    Generates new questions for a submission while keeping questions that are 'locked'.

   The request body should contain:
    - `limit`: The total number of questions desired after generation (capped at 10).
    - `focus_words`: An optional list of words to focus the generated questions on.
    - `grade_level`: An optional reading grade level for the questions (e.g., '5th grade').
    """

    # Count locked questions and check if the requested limit is valid.
    num_locked_questions = sum(1 for q in submission.questions if q.edel_lock)

    if request_body.limit < num_locked_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The desired limit ({request_body.limit}) cannot be less than the number of locked questions ({num_locked_questions}). Please unlock some questions or increase the limit."
        )

    # Delete unlocked questions.
    # We iterate over a copy of the list to safely delete items from the database collection.
    for q in list(submission.questions):
        if not q.edel_lock:
            db.delete(q)

    # Calculate how many new questions to generate.
    num_to_generate = request_body.limit - num_locked_questions

    if num_to_generate > 0:
        try:
            generated_questions: List[Dict[str, Any]] = await ai_service.generate_questions(
                submission.text_content,
                question_type=request_body.question_type,
                limit=num_to_generate,
                db=db,
                user=submission.user,
                focus_words=request_body.focus_words,
                grade_level=request_body.grade_level
            )
            # Create new question objects and add them to the submission
            for q_data in generated_questions:
                new_question = models.Question(
                    stories_id=submission.id,
                    question_type=request_body.question_type.value,
                    **q_data
                )
                db.add(new_question)
        except (ConnectionError, ValueError, ValidationError) as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to generate questions: {e}"
            )

    db.commit()
    db.refresh(submission)

    return submission.questions