from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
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
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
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

@router.put("/{user_id}", response_model=schemas.UserInDB)
def update_user(user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Updates a user's information (admin access required)."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    for key, value in user.dict(exclude_unset=True).items():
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
