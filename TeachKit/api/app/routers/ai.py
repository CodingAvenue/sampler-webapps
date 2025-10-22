from fastapi import APIRouter, HTTPException, status, Depends
from typing import List, Optional
from sqlalchemy.orm import Session

from ..services import ai_service
from .. import schemas, models
from ..database import get_db

router = APIRouter(
    prefix="/ai",
    tags=["AI Service"],
)


@router.post("/sampler", response_model=List[str])
async def sample_ai_service(
    text_request: schemas.StoryCreateRequest,
    provider_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """
    Health check and sampler for the AI question generation service.

    This unauthenticated endpoint sends a text prompt to the AI service
    and returns a sample of generated questions as a list of strings.
    It can be used to verify the AI service is reachable and operational.
    """
    endpoint_to_use = None
    if provider_id:
        endpoint_to_use = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == provider_id).first()
        if not endpoint_to_use:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"AI provider with id {provider_id} not found."
            )

    try:
        # If endpoint_to_use is None, it will use the default endpoint
        generated_questions = await ai_service.generate_questions(
            text=text_request.text,
            question_type="short_answer",
            limit=3,
            db=db,
            endpoint=endpoint_to_use
        )
        question_texts = [q['question_text'] for q in generated_questions]
        return question_texts
    except (ConnectionError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service is unavailable: {e}"
        )