from fastapi import APIRouter, HTTPException, status
from typing import List

from .. import schemas
from ..services import ai_service

router = APIRouter(
    prefix="/ai",
    tags=["AI Service"],
)


@router.post("/sampler", response_model=List[str])
async def sample_ai_service(
    text_request: schemas.TextSubmissionRequest,
):
    """
    Health check and sampler for the AI question generation service.

    This unauthenticated endpoint sends a text prompt to the AI service
    and returns a sample of generated questions as a list of strings.
    It can be used to verify the AI service is reachable and operational.
    """
    try:
        question_texts = await ai_service.generate_questions_from_text(text_request.text, limit=3)
        return question_texts
    except (ConnectionError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service is unavailable: {e}"
        )