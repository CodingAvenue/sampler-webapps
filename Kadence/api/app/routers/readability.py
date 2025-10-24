from fastapi import APIRouter, HTTPException
from .. import schemas
from ..services import readability_service

# Create an APIRouter instance
router = APIRouter(
    prefix="/readability",
    tags=["Readability"],
)


@router.post("/sample", response_model=schemas.ReadabilityScores)
def sample_readability_score(
    story_request: schemas.StoryCreateRequest,
):
    """
    Calculates readability scores for a sample text.

    This endpoint is unauthenticated and does not save the submission.
    It provides a quick way to test the readability scoring.
    """
    try:
        raw_scores = readability_service.calculate_all_scores(story_request.text)
        
        rounded_scores = {k: round(v, 2) for k, v in raw_scores.items()}
        return rounded_scores
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
