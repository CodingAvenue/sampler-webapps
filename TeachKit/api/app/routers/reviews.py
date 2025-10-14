from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload, subqueryload
from typing import List

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/reviews",
    tags=["Assessment Reviews"],
)

def get_review_for_user(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
) -> models.AssessmentReview:
    """
    Dependency to get a review and verify user access.
    Only an admin or creator can access reviews.
    """
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access reviews"
        )

    review = db.query(models.AssessmentReview).filter(models.AssessmentReview.id == review_id).first()
    if not review:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")

    return review

@router.post("/", response_model=schemas.AssessmentReview, status_code=status.HTTP_201_CREATED)
def create_assessment_review(
    review_create: schemas.AssessmentReviewCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Starts a new review for a given assessment.
    Requires ADMIN or CREATOR role.
    """
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators or creators can start a review.")

    # Check if the assessment exists and is completed
    assessment = db.query(models.Assessment).filter(models.Assessment.id == review_create.assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
    if not assessment.completed_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot review an assessment that is not yet completed.")

    # Check if a review for this assessment already exists
    existing_review = db.query(models.AssessmentReview).filter(models.AssessmentReview.assessment_id == review_create.assessment_id).first()
    if existing_review:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"A review for assessment {review_create.assessment_id} already exists.")

    db_review = models.AssessmentReview(**review_create.dict())
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review

@router.get("/", response_model=List[schemas.AssessmentReview])
def get_all_reviews(
    is_pending: bool = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves all assessment reviews, with optional filtering by pending status.
    Requires ADMIN or CREATOR role.
    """
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to view reviews.")

    query = db.query(models.AssessmentReview)
    if is_pending is not None:
        query = query.filter(models.AssessmentReview.is_pending == is_pending)

    reviews = query.order_by(models.AssessmentReview.id.desc()).all()
    return reviews

@router.get("/story-assessment-reviews", response_model=List[schemas.StoryReviewDetail])
def get_story_assessment_reviews(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves reviews for assessments linked to stories owned by the current user (creator/admin).
    """
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource."
        )

    # Query to join reviews with assessments, stories, and the explorer (user who took assessment)
    results = db.query(
        models.AssessmentReview,
        models.Story.text_content,
        models.User.username,
        models.Assessment.explorer_id,
        models.Assessment.completed_at,
        models.Story.id
    ).join(
        models.Assessment, models.AssessmentReview.assessment_id == models.Assessment.id
    ).join(
        models.Story, models.Assessment.story_id == models.Story.id
    ).join(
        models.User, models.Assessment.explorer_id == models.User.id
    ).filter(models.Story.user_id == current_user.id).order_by(models.AssessmentReview.id.desc()).all()

    # Format the results into the response model
    response = [schemas.StoryReviewDetail(
        review_id=review.id, assessment_id=review.assessment_id, is_pending=review.is_pending,
        story_text=story_text, explorer_username=explorer_username, explorer_id=explorer_id,
        completed_at=completed_at, story_id=story_id
    ) for review, story_text, explorer_username, explorer_id, completed_at, story_id in results]

    return response

@router.get("/{review_id}", response_model=schemas.AssessmentReview)
def get_review(review: models.AssessmentReview = Depends(get_review_for_user)):
    """
    Retrieves a specific assessment review by its ID.
    """
    return review

@router.get("/{review_id}/detail", response_model=schemas.AssessmentReviewDetail)
def get_review_detail(
    review: models.AssessmentReview = Depends(get_review_for_user),
    db: Session = Depends(get_db)
):
    """
    Retrieves a specific assessment review along with the full context of the
    assessment, including the story, explorer, answers, and questions.
    Requires ADMIN or CREATOR role.
    """
    # The `get_review_for_user` dependency already fetches the review.
    # We can use its ID to fetch it again with all the relationships we need.
    detailed_review = db.query(models.AssessmentReview).filter(
        models.AssessmentReview.id == review.id
    ).options(
        subqueryload(models.AssessmentReview.scores),
        joinedload(models.AssessmentReview.assessment).joinedload(models.Assessment.story),
        joinedload(models.AssessmentReview.assessment).joinedload(models.Assessment.explorer),
        joinedload(models.AssessmentReview.assessment).subqueryload(models.Assessment.answers).joinedload(models.AssessmentAnswer.question)
    ).first()

    return detailed_review


@router.put("/{review_id}", response_model=schemas.AssessmentReview)
def update_review(
    review_update: schemas.AssessmentReviewUpdate,
    review: models.AssessmentReview = Depends(get_review_for_user),
    db: Session = Depends(get_db)
):
    """
    Updates a review, e.g., to mark it as complete or add comments.
    """
    update_data = review_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(review, key, value)

    db.commit()
    db.refresh(review)
    return review

@router.post("/{review_id}/scores", response_model=schemas.AssessmentReview)
def upsert_answer_scores(
    review_id: int,
    scores_in: List[schemas.AssessmentAnswerScoreCreate],
    review: models.AssessmentReview = Depends(get_review_for_user),
    db: Session = Depends(get_db)
):
    """
    Creates or updates scores for answers within a specific review.
    """
    for score_data in scores_in:
        # Ensure the answer belongs to the assessment being reviewed
        answer = db.query(models.AssessmentAnswer).filter(models.AssessmentAnswer.id == score_data.assessment_answer_id).first()
        if not answer or answer.assessment_id != review.assessment_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Answer ID {score_data.assessment_answer_id} does not belong to the assessment under review.")

        # Check if a score for this answer already exists in this review
        db_score = db.query(models.AssessmentAnswerScore).filter(
            models.AssessmentAnswerScore.assessment_review_id == review_id,
            models.AssessmentAnswerScore.assessment_answer_id == score_data.assessment_answer_id
        ).first()

        if db_score:
            # Update existing score
            update_data = score_data.dict(exclude_unset=True)
            for key, value in update_data.items():
                setattr(db_score, key, value)
        else:
            # Create new score
            db_score = models.AssessmentAnswerScore(assessment_review_id=review_id, **score_data.dict())
            db.add(db_score)

    db.commit()
    db.refresh(review)
    return review

@router.put("/{review_id}/answers/{answer_id}/score", response_model=schemas.AssessmentAnswerScore)
def upsert_single_answer_score(
    review_id: int,
    answer_id: int,
    score_in: schemas.AssessmentAnswerScoreBase,
    review: models.AssessmentReview = Depends(get_review_for_user),
    db: Session = Depends(get_db)
):
    """
    Creates or updates the score for a single answer within a specific review.
    This provides a more granular way to score answers one by one.
    """
    # The `get_review_for_user` dependency already validates the review_id and user access.

    # Ensure the answer belongs to the assessment being reviewed.
    answer = db.query(models.AssessmentAnswer).filter(models.AssessmentAnswer.id == answer_id).first()
    if not answer or answer.assessment_id != review.assessment_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Answer ID {answer_id} does not belong to the assessment under review.")

    # Check if a score for this answer already exists in this review.
    db_score = db.query(models.AssessmentAnswerScore).filter(
        models.AssessmentAnswerScore.assessment_review_id == review_id,
        models.AssessmentAnswerScore.assessment_answer_id == answer_id
    ).first()

    if db_score:
        # Update existing score
        update_data = score_in.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_score, key, value)
    else:
        # Create new score
        db_score = models.AssessmentAnswerScore(assessment_review_id=review_id, assessment_answer_id=answer_id, **score_in.dict())
        db.add(db_score)

    db.commit()
    db.refresh(db_score)
    return db_score