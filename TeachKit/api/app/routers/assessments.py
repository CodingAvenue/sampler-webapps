from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.orm import subqueryload
from typing import List
from enum import Enum

from datetime import datetime
from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"],
)

class AssessmentStatus(str, Enum):
    ALL = "all"
    COMPLETED = "completed"
    OPEN = "open"

@router.post("/", response_model=schemas.Assessment, status_code=status.HTTP_201_CREATED)
def start_new_assessment(
    assessment_create: schemas.AssessmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Starts a new assessment for a given story for the current explorer.
    An assessment record is created, but it is not yet completed.
    """
    # Check if the story exists
    story = db.query(models.Story).filter(models.Story.id == assessment_create.story_id).first()
    if not story:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")
    # Check if the story has questions before creating an assessment
    if not story.questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Story has no questions")
    # Create the new assessment, linking it to the current user (explorer) and the story
    db_assessment = models.Assessment(
        story_id=assessment_create.story_id,
        explorer_id=current_user.id,
    )
    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)

    return db_assessment

@router.delete("/{assessment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Deletes an assessment.
    Only the user who created the assessment can delete it.
    Deleting an assessment will also delete all of its associated answers and reviews.
    """
    db_assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()

    if not db_assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")

    if db_assessment.explorer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to delete this assessment")

    db.delete(db_assessment)
    db.commit()

@router.get("/", response_model=List[schemas.Assessment])
def get_my_assessments(
    status: AssessmentStatus = AssessmentStatus.ALL,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves assessments for the current explorer, with optional filtering by status.
    - `all`: Retrieves all assessments (default).
    - `completed`: Retrieves only completed assessments.
    - `open`: Retrieves only assessments that are not yet completed.
    """
    query = db.query(models.Assessment).filter(
        models.Assessment.explorer_id == current_user.id
    ).options(subqueryload(models.Assessment.reviews))

    if status == AssessmentStatus.COMPLETED:
        query = query.filter(models.Assessment.completed_at.isnot(None))
    elif status == AssessmentStatus.OPEN:
        query = query.filter(models.Assessment.completed_at.is_(None))

    assessments = query.order_by(models.Assessment.created_at.desc()).all()
    return assessments

@router.get("/{assessment_id}", response_model=schemas.Assessment)
def get_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves a specific assessment by its ID.
    Only the user who took the assessment or an administrator can access it.
    """
    assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()

    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")

    # Check for ownership or admin privileges
    if assessment.explorer_id != current_user.id and current_user.role != models.UserRole.ADMINISTRATOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this assessment"
        )
    return assessment

@router.patch("/{assessment_id}/answers", response_model=schemas.Assessment)
def upsert_assessment_answers(
    assessment_id: int,
    answers_in: schemas.AssessmentSubmit,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Creates or updates answers for a specific assessment.
    This allows submitting answers in batches or one by one.
    This endpoint does not finalize or score the assessment.
    """
    # Retrieve the assessment and ensure it belongs to the current user
    db_assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()

    if not db_assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
    if db_assessment.explorer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to modify this assessment")
    if db_assessment.completed_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This assessment has already been completed")

    for answer_data in answers_in.answers:
        # Check if the question is valid for the story
        question = db.query(models.Question).filter(models.Question.id == answer_data.question_id).first()
        if not question or question.stories_id != db_assessment.story_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Question with id {answer_data.question_id} is not valid for this story's assessment.")

        # Check if an answer for this question already exists
        db_answer = db.query(models.AssessmentAnswer).filter(
            models.AssessmentAnswer.assessment_id == assessment_id,
            models.AssessmentAnswer.question_id == answer_data.question_id
        ).first()

        if db_answer:
            # Update existing answer
            db_answer.selected_choice_index = answer_data.selected_choice_index
            db_answer.answer_text = answer_data.answer_text
        else:
            # Create new answer
            db_answer = models.AssessmentAnswer(
                assessment_id=assessment_id,
                question_id=answer_data.question_id,
                selected_choice_index=answer_data.selected_choice_index,
                answer_text=answer_data.answer_text,
            )
            db.add(db_answer)

    db.commit()
    db.refresh(db_assessment)
    return db_assessment

@router.post("/{assessment_id}/complete", response_model=schemas.Assessment)
def complete_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Finalizes an assessment. This action grades all submitted answers,
    calculates the final score, and marks the assessment as complete.
    Upon completion, it also automatically creates a pending review record.
    """
    db_assessment = db.query(models.Assessment).filter(models.Assessment.id == assessment_id).first()

    if not db_assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
    # Allow admin to complete any assessment, but user can only complete their own
    if (db_assessment.explorer_id != current_user.id and
            current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to complete this assessment")
    if db_assessment.completed_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This assessment has already been completed")

    total_questions = 0
    correct_answers = 0

    # Grade all answers for this assessment
    for answer in db_assessment.answers:
        total_questions += 1
        # We need to access the related question to get the correct answer index
        question = answer.question
        if question.correct_answer_index is not None and answer.selected_choice_index is not None:
            answer.is_correct = (question.correct_answer_index == answer.selected_choice_index)
            if answer.is_correct:
                correct_answers += 1

    # Calculate score and finalize the assessment
    db_assessment.score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    db_assessment.completed_at = datetime.utcnow()

    # Automatically create a pending review for this assessment
    new_review = models.AssessmentReview(assessment_id=db_assessment.id, is_pending=True)
    db.add(new_review)

    db.commit()
    db.refresh(db_assessment)

    return db_assessment