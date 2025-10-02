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
    locked_question_ids: Optional[Set[int]] = Field(default=None, description="A list of existing question IDs to keep.")

router = APIRouter(
    prefix="/submissions",
    tags=["Submissions"],
)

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
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Retrieves a specific text submission."""
    submission = db.query(models.TextSubmission).filter(
        models.TextSubmission.id == submission_id
    ).first()

    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    if submission.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this submission"
        )
    
    return submission

@router.delete("/{submission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Deletes a specific text submission for the current user or an admin."""
    submission = db.query(models.TextSubmission).filter(
        models.TextSubmission.id == submission_id
    ).first()

    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")

    if submission.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this submission"
        )

    db.delete(submission)
    db.commit()
    return

@router.get("/{submission_id}/questions", response_model=List[schemas.Question])
def get_questions_for_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Retrieves all questions for a specific text submission."""
    # Reuse the logic from get_submission to find and authorize access
    submission = get_submission(submission_id, db, current_user)
    return submission.questions


@router.delete("/{submission_id}/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    submission_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Deletes a specific question from a submission."""
    # First, get the submission and verify the current user has access to it.
    submission = get_submission(submission_id, db, current_user)

    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.text_submission_id == submission.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this submission")

    db.delete(question)
    db.commit()
    return

@router.patch("/{submission_id}/questions/{question_id}/lock", response_model=schemas.Question)
def lock_unlock_question(
    submission_id: int,
    question_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Toggles the lock status of a specific question.
    """
    # First, get the submission and verify the current user has access to it.
    submission = get_submission(submission_id, db, current_user)

    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.text_submission_id == submission.id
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
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Generates new questions for a submission while keeping specified 'locked' ones.

   The request body should contain:
    - `limit`: The total number of questions desired after generation (capped at 10).
    - `focus_words`: An optional list of words to focus the generated questions on.
    - `grade_level`: An optional reading grade level for the questions (e.g., '5th grade').
    - `locked_question_ids`: An optional list of existing question IDs to keep.
    """

    # Reuse the logic from get_submission to find and authorize access
    submission = get_submission(submission_id, db, current_user)

    locked_ids_set = request_body.locked_question_ids if request_body.locked_question_ids else set()
    questions_to_keep = []
    questions_to_delete = []



    # Partition existing questions into ones to keep and ones to delete
    for q in submission.questions:
        if q.id in locked_ids_set:
            questions_to_keep.append(q)
        else:
            questions_to_delete.append(q)

    # Validate that all provided locked_question_ids were valid for this submission
    if len(locked_ids_set) != len(questions_to_keep):
        found_ids = {q.id for q in questions_to_keep}
        invalid_ids = locked_ids_set - found_ids
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The following question IDs are invalid or do not belong to this submission: {list(invalid_ids)}"
        )

    # The desired total number of questions cannot be less than the number of locked questions
    if request_body.limit < len(questions_to_keep):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The desired limit ({request_body.limit}) cannot be less than the number of locked questions ({len(questions_to_keep)})."
        )

    # Delete questions that are not locked
    for q in questions_to_delete:
        db.delete(q)

    num_to_generate = request_body.limit - len(questions_to_keep)

    if num_to_generate > 0:
        try:
            generated_questions: List[Dict[str, Any]] = await ai_service.generate_questions(
                submission.text_content,
                question_type=request_body.question_type,
                limit=num_to_generate,
                focus_words=request_body.focus_words,
                grade_level=request_body.grade_level
            )
            # Create new question objects and add them to the submission
            for q_data in generated_questions:
                new_question = models.Question(text_submission_id=submission.id, **q_data)
                db.add(new_question)
        except (ConnectionError, ValueError, ValidationError) as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to generate questions: {e}"
            )

    db.commit()
    db.refresh(submission)

    return submission.questions