from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user
from ..services import ai_service

router = APIRouter(
    prefix="/submissions",
    tags=["Submissions"],
)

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
    submission = db.query(models.TextSubmission).filter(
        models.TextSubmission.id == submission_id
    ).first()

    if submission is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )

    if submission.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this submission"
        )

    try:
        question_texts = await ai_service.generate_questions_from_text(submission.text_content)
    except (ConnectionError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to generate questions: {e}"
        )

    submission.questions = [models.Question(question_text=q_text) for q_text in question_texts]

    db.add(submission)
    db.commit()
    db.refresh(submission)

    return submission.questions