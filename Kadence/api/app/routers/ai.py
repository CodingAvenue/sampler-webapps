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
    request_data: schemas.AISamplerRequest,
    db: Session = Depends(get_db)
):
    """
    Health check and sampler for the AI question generation service.

    This unauthenticated endpoint sends a text prompt to the AI service
    and returns a sample of generated questions as a list of strings.
    It can be used to verify the AI service is reachable and operational.
    """
    endpoint_to_use = None

    provider_id = request_data.provider_id

    print('>>>> AI SAMPLE REQUEST RECEIVED <<<<')
    print(provider_id)

    if provider_id:
        endpoint_to_use = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == provider_id).first()
        print(endpoint_to_use)
        if not endpoint_to_use:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"AI provider with ID {provider_id} not found."
            )

    try:
        # If endpoint_to_use is None, it will use the default endpoint
        generated_questions = await ai_service.generate_questions(
            text=request_data.text,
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