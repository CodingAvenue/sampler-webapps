import textstat
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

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

@router.post("/{submission_id}/questions", response_model=List[schemas.Question], status_code=status.HTTP_201_CREATED)
async def create_questions_for_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Generates questions for a specific text submission using an AI service
    and saves them to the database. Replaces any existing questions.
    """
    # Reuse the logic from get_submission to find and authorize access
    submission = get_submission(submission_id, db, current_user)

    try:
        question_texts = await ai_service.generate_questions_from_text(submission.text_content)
    except (ConnectionError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to generate questions: {e}"
        )

    # Overwrite existing questions with the new ones
    submission.questions = [models.Question(question_text=q_text) for q_text in question_texts]

    db.add(submission)
    db.commit()
    db.refresh(submission)

    return submission.questions