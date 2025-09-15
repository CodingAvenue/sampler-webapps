import textstat
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user

# Create an APIRouter instance
router = APIRouter(
    prefix="/score",
    tags=["Readability"],
)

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

@router.post("/", response_model=schemas.TextSubmissionResponse)
def get_readability_score(
    text_request: schemas.TextSubmissionRequest,
    db: Session = Depends(get_db),
    current_user: schemas.UserInDB = Depends(get_current_user)
):
    """Calculates all readability scores for a text and saves the submission."""
    try:
        raw_scores = _calculate_all_scores(text_request.text)

        # Save all the scores to the database
        db_submission = models.TextSubmission(
            text_content=text_request.text,
            user_id=current_user.id,
            **raw_scores
        )
        db.add(db_submission)
        db.commit()
        db.refresh(db_submission)

        # Round scores for the response
        rounded_scores = {k: round(v, 2) for k, v in raw_scores.items()}

        return {
            "scores": rounded_scores,
            "message": f"All readability scores for your text have been saved as submission #{db_submission.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sample", response_model=schemas.ReadabilityScores)
def sample_readability_score(
    text_request: schemas.TextSubmissionRequest,
):
    """
    Calculates readability scores for a sample text.

    This endpoint is unauthenticated and does not save the submission.
    It provides a quick way to test the readability scoring.
    """
    try:
        raw_scores = _calculate_all_scores(text_request.text)
        
        rounded_scores = {k: round(v, 2) for k, v in raw_scores.items()}
        return rounded_scores
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
