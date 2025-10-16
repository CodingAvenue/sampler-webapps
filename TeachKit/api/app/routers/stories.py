from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from typing import List, Optional, Set, Dict, Any
from enum import Enum

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user
from ..services import ai_service, readability_service

# Pydantic model for the request body of question generation
from pydantic import BaseModel, Field, ValidationError

class QuestionType(str, Enum):
    SHORT_ANSWER = "short_answer"
    MULTIPLE_CHOICE = "multiple_choice"
class QuestionGenerationRequest(BaseModel):
    question_type: QuestionType = Field(default=QuestionType.SHORT_ANSWER, description="The type of questions to generate.")
    limit: int = Field(default=5, gt=0, le=10, description="The total number of questions desired after generation.")
    focus_words: Optional[List[str]] = Field(default=None, description="A list of words to focus the generated questions on.")
    grade_level: Optional[str] = Field(default=None, description="The desired reading grade level for the questions (e.g., '5th grade').")

router = APIRouter(
    prefix="/stories",
    tags=["Stories"],
)

def get_story_for_user(
    story_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
) -> models.Story:
    """
    Dependency to get a story and verify user access. Access is granted if:
    - The user is the owner of the story.
    - The user is an administrator.
    - The user is a member of a group the story is shared with.
    """
    # Eagerly load the story's groups to check for shared access
    story = db.query(models.Story).options(joinedload(models.Story.groups)).filter(
        models.Story.id == story_id
    ).first()

    if story is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Story not found")

    # 1. Check for ownership or admin role
    if story.user_id == current_user.id or current_user.role == models.UserRole.ADMINISTRATOR:
        return story

    # 2. Check for group membership
    user_group_ids = {group.id for group in current_user.groups}
    story_group_ids = {group.id for group in story.groups}
    if not user_group_ids.isdisjoint(story_group_ids):
        return story

    # 3. If no access conditions are met, deny access
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this resource"
    )

@router.post("/", response_model=schemas.StoryResponse, status_code=status.HTTP_201_CREATED)
def create_story(
    story_request: schemas.StoryCreateRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Calculates readability scores for a text and saves it as a new submission."""
    try:
        raw_scores = readability_service.calculate_all_scores(story_request.text)

        db_story = models.Story(
            text_content=story_request.text,
            user_id=current_user.id,
            **raw_scores
        )
        db.add(db_story)
        db.commit()
        db.refresh(db_story)

        rounded_scores = {k: round(v, 2) for k, v in raw_scores.items()}

        return {
            "scores": rounded_scores,
            "message": f"All readability scores for your text have been saved as story #{db_story.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/", response_model=List[schemas.StoryDetail])
def get_my_stories(current_user: models.User = Depends(get_current_user)):
    """Retrieves all stories for the currently authenticated user."""
    return current_user.stories

@router.get("/shared-with-me", response_model=List[schemas.StoryDetail])
def get_stories_shared_with_me(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves stories that are shared with any group the current user belongs to.
    """
    if not current_user.groups:
        return []

    user_group_ids = {group.id for group in current_user.groups}

    # Find stories linked to the user's groups
    shared_stories = db.query(models.Story).join(models.Story.groups).filter(
        models.Group.id.in_(user_group_ids)
    ).options(
        joinedload(models.Story.groups).joinedload(models.Group.owner) # Eager load groups and their owners
    ).distinct().all()

    # Augment story objects with the groups they are shared through
    for story in shared_stories:
        # Filter the story's groups to only include those the user is a member of
        relevant_groups = [group for group in story.groups if group.id in user_group_ids]
        story.shared_via_groups = relevant_groups

    return shared_stories

@router.get("/public", response_model=List[schemas.StoryDetail])
def get_public_stories(db: Session = Depends(get_db)):
    """Retrieves all stories that are marked as public."""
    stories = db.query(models.Story).filter(
        models.Story.is_public == True
    ).order_by(
        models.Story.submission_date.desc()
    ).all()
    return stories

@router.get("/public/{story_id}", response_model=schemas.StoryDetail)
def get_public_story(
    story_id: int,
    db: Session = Depends(get_db)
):
    """Retrieves a specific public story by its ID."""
    story = db.query(models.Story).filter(
        models.Story.id == story_id,
        models.Story.is_public == True
    ).first()

    if not story:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Public story not found"
        )
    return story

@router.get("/public/{story_id}/questions", response_model=List[schemas.Question])
def get_public_story_questions(
    story_id: int,
    db: Session = Depends(get_db)
):
    """Retrieves all questions for a specific public story."""
    story = db.query(models.Story).filter(
        models.Story.id == story_id,
        models.Story.is_public == True
    ).first()

    if not story:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Public story not found"
        )

    return story.questions

@router.get("/{story_id}", response_model=schemas.StoryDetail)
def get_story(
    story_id: int,
    story: models.Story = Depends(get_story_for_user)
):
    """Retrieves a specific story."""
    return story

@router.put("/{story_id}", response_model=schemas.StoryDetail)
def update_story_text(
    story_update: schemas.StoryTextUpdate,
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """
    Updates the text content of a story.

    When the text is updated, this endpoint will:
    1. Erase all existing questions associated with the story.
    2. Erase all existing assessments (and their answers) for the story.
    3. Recalculate and update the readability scores.
    """
    story.text_content = story_update.text

    # Erase existing assessments. The cascade will handle their answers and reviews.
    for assessment in story.assessments:
        db.delete(assessment)

    # Erase existing questions
    # The cascade will handle related assessment answers, but assessments are already being deleted.
    for question in story.questions:
        db.delete(question)

    # Recalculate and update readability scores
    new_scores = readability_service.calculate_all_scores(story.text_content)
    for key, value in new_scores.items():
        setattr(story, key, value)

    db.commit()
    db.refresh(story)
    return story

@router.delete("/{story_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_story(
    story_id: int,
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """Deletes a specific story for the current user or an admin."""
    db.delete(story)
    db.commit()
    return

@router.patch("/{story_id}/public", response_model=schemas.StoryDetail)
def toggle_story_public_status(
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """
    Toggles the public visibility of a story.
    Only the story owner or an administrator can perform this action.
    This action is blocked if the story has any associated assessments.
    """
    if story.assessments:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot change public status of a story that has one or more assessments. Please delete the assessments first."
        )
    story.is_public = not story.is_public
    db.commit()
    db.refresh(story)
    return story

@router.post("/{story_id}/groups", response_model=schemas.StoryDetail)
def link_groups_to_story(
    story_id: int,
    group_management: schemas.StoryGroupManagement,
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """
    Links one or more groups to a story, replacing any existing group links.
    Requires story ownership or admin access.
    """
    # The `get_story_for_user` dependency handles ownership checks and 404s for the story.

    # An empty list will clear all group associations
    if not group_management.group_ids:
        story.groups = []
    else:
        # Fetch the groups to be linked
        groups_to_link = db.query(models.Group).filter(models.Group.id.in_(group_management.group_ids)).all()

        # Replace the story's groups with the new list
        story.groups = groups_to_link

    db.commit()
    db.refresh(story)

    return story


@router.get("/{story_id}/questions", response_model=List[schemas.Question])
def get_questions_for_story(
    story: models.Story = Depends(get_story_for_user)
):
    """Retrieves all questions for a specific story."""
    return story.questions


@router.delete("/{story_id}/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    story_id: int,
    question_id: int,
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """Deletes a specific question from a submission."""
    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.stories_id == story.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this story")

    db.delete(question)
    db.commit()
    return

@router.patch("/{story_id}/questions/{question_id}", response_model=schemas.Question)
def update_question(
    story_id: int,
    question_id: int,
    question_update: schemas.QuestionUpdate,
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """
    Updates the details of a specific question (e.g., text, choices).
    A question cannot be edited if it is locked.
    """
    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.stories_id == story.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this story")

    if question.edel_lock:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot edit a locked question.")

    update_data = question_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(question, key, value)

    db.commit()
    db.refresh(question)
    return question

@router.patch("/{story_id}/questions/{question_id}/lock", response_model=schemas.Question)
def lock_unlock_question(
    story_id: int,
    question_id: int,
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """
    Toggles the lock status of a specific question.
    """
    # Find the question within that submission.
    question = db.query(models.Question).filter(
        models.Question.id == question_id,
        models.Question.stories_id == story.id
    ).first()

    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found on this story")

    question.edel_lock = not question.edel_lock
    db.commit()
    db.refresh(question)
    return question

@router.post("/{story_id}/questions", response_model=List[schemas.Question], status_code=status.HTTP_201_CREATED)
async def create_questions_for_story(
    story_id: int,
    request_body: QuestionGenerationRequest, # Now accepting a Pydantic model for the body
    story: models.Story = Depends(get_story_for_user),
    db: Session = Depends(get_db)
):
    """
    Generates new questions for a story while keeping questions that are 'locked'.

   The request body should contain:
    - `limit`: The total number of questions desired after generation (capped at 10).
    - `focus_words`: An optional list of words to focus the generated questions on.
    - `grade_level`: An optional reading grade level for the questions (e.g., '5th grade').
    """

    # Count locked questions and check if the requested limit is valid.
    num_locked_questions = sum(1 for q in story.questions if q.edel_lock)

    if request_body.limit < num_locked_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"The desired limit ({request_body.limit}) cannot be less than the number of locked questions ({num_locked_questions}). Please unlock some questions or increase the limit."
        )

    # Delete unlocked questions.
    # We iterate over a copy of the list to safely delete items from the database collection.
    for q in list(story.questions):
        if not q.edel_lock:
            db.delete(q)

    # Calculate how many new questions to generate.
    num_to_generate = request_body.limit - num_locked_questions

    if num_to_generate > 0:
        try:
            generated_questions: List[Dict[str, Any]] = await ai_service.generate_questions(
                story.text_content,
                question_type=request_body.question_type,
                limit=num_to_generate,
                db=db,
                user=story.user,
                focus_words=request_body.focus_words,
                grade_level=request_body.grade_level
            )
            # Create new question objects and add them to the story
            for q_data in generated_questions:
                new_question = models.Question(
                    stories_id=story.id,
                    question_type=request_body.question_type.value,
                    **q_data
                )
                db.add(new_question)
        except (ConnectionError, ValueError, ValidationError) as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to generate questions: {e}"
            )

    db.commit()
    db.refresh(story)

    return story.questions