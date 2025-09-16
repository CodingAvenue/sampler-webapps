from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List
from .. import models, schemas, auth
from ..database import get_db
from ..dependencies import get_current_user, get_current_admin

# Create an APIRouter instance
router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.post("/", response_model=schemas.UserInDB, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Creates a new user (admin access required)."""
    existing_user = db.query(models.User).filter(
        or_(models.User.username == user.username, models.User.email == user.email)
    ).first()
    if existing_user:
        if existing_user.username == user.username:
            raise HTTPException(status_code=400, detail="Username already registered")
        else:
            raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        is_admin=False # All new users are non-admin by default
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/", response_model=List[schemas.UserInDB])
def get_users(db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Retrieves a list of all users (admin access required)."""
    users = db.query(models.User).all()
    return users

@router.get("/me", response_model=schemas.UserInDB)
def read_users_me(current_user: schemas.UserInDB = Depends(get_current_user)):
    """Retrieves details of the currently authenticated user."""
    return current_user

@router.get("/me/submissions", response_model=List[schemas.TextSubmissionDetail])
def get_my_submissions(current_user: models.User = Depends(get_current_user)):
    """Retrieves all text submissions for the currently authenticated user."""
    return current_user.submissions

@router.delete("/me/submissions/{submission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Deletes a specific text submission for the currently authenticated user."""
    submission = db.query(models.TextSubmission).filter(
        models.TextSubmission.id == submission_id,
        models.TextSubmission.user_id == current_user.id
    ).first()

    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found or you do not have permission to delete it")

    db.delete(submission)
    db.commit()
    return

@router.put("/{user_id}", response_model=schemas.UserInDB)
def update_user(user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Updates a user's information (admin access required)."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user.dict(exclude_unset=True)

    if 'username' in update_data and update_data['username'] != db_user.username:
        if db.query(models.User).filter(models.User.username == update_data['username']).first():
            raise HTTPException(status_code=400, detail="Username already registered")

    if 'email' in update_data and update_data['email'] != db_user.email:
        if db.query(models.User).filter(models.User.email == update_data['email']).first():
            raise HTTPException(status_code=400, detail="Email already registered")

    for key, value in update_data.items():
        setattr(db_user, key, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Deletes a user (admin access required)."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    db.commit()
    return
