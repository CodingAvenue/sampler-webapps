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

@router.post("/", response_model=schemas.TextSubmissionResponse)
def get_readability_score(
    text_request: schemas.TextSubmissionRequest,
    db: Session = Depends(get_db),
    current_user: schemas.UserInDB = Depends(get_current_user)
):
    """Calculates all readability scores for a text and saves the submission."""
    try:
        # Calculate all the readability scores
        fk_grade = textstat.flesch_kincaid_grade(text_request.text)
        fre_score = textstat.flesch_reading_ease(text_request.text)
        gunning_fog = textstat.gunning_fog(text_request.text)
        ari = textstat.automated_readability_index(text_request.text)
        smog = textstat.smog_index(text_request.text)
        coleman_liau = textstat.coleman_liau_index(text_request.text)

        # Save all the scores to the database
        db_submission = models.TextSubmission(
            text_content=text_request.text,
            flesch_kincaid_grade=fk_grade,
            flesch_reading_ease=fre_score,
            gunning_fog_index=gunning_fog,
            automated_readability_index=ari,
            smog_grade_level=smog,
            coleman_liau_index=coleman_liau,
            user_id=current_user.id
        )
        db.add(db_submission)
        db.commit()
        db.refresh(db_submission)

        return {
            "scores": {
                "flesch_kincaid_grade": round(fk_grade, 2),
                "flesch_reading_ease": round(fre_score, 2),
                "gunning_fog_index": round(gunning_fog, 2),
                "automated_readability_index": round(ari, 2),
                "smog_grade_level": round(smog, 2),
                "coleman_liau_index": round(coleman_liau, 2),
            },
            "message": f"All readability scores for your text have been saved as submission #{db_submission.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
