from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
from sqlalchemy.orm import Session

from .. import schemas
from ..services import ai_service
from ..database import get_db

router = APIRouter(
    prefix="/ai",
    tags=["AI Service"],
)


@router.post("/sampler", response_model=List[str])
async def sample_ai_service(
    text_request: schemas.TextSubmissionRequest,
    db: Session = Depends(get_db),
):
    """
    Health check and sampler for the AI question generation service.

    This unauthenticated endpoint sends a text prompt to the AI service
    and returns a sample of generated questions as a list of strings.
    It can be used to verify the AI service is reachable and operational.
    """
    try:
        # We pass db but no user, so it will use the default endpoint
        generated_questions = await ai_service.generate_questions(
            text=text_request.text,
            question_type="short_answer",
            limit=3,
            db=db
        )
        question_texts = [q['question_text'] for q in generated_questions]
        return question_texts
    except (ConnectionError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service is unavailable: {e}"
        )