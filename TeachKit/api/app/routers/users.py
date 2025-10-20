from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from .. import models, schemas, auth
from ..database import get_db
from ..dependencies import get_current_user, get_current_admin

# Create an APIRouter instance
router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.post("/", response_model=schemas.UserInDB, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Creates a new user.
    - Administrators can create users with any role.
    - Creators can only create users with the 'explorer' role.
    """
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to create users.")

    # If the creator is creating a user, force the role to be EXPLORER
    user_role = user.role
    if current_user.role == models.UserRole.CREATOR:
        user_role = models.UserRole.EXPLORER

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
        role=user_role,
        created_by_id=current_user.id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/", response_model=List[schemas.UserInDB])
def get_users(
    db: Session = Depends(get_db),
    admin: schemas.UserInDB = Depends(get_current_admin),
    role: Optional[models.UserRole] = None
):
    """
    Retrieves a list of all users (admin access required).
    Can be filtered by role (e.g., /users?role=explorer).
    """
    query = db.query(models.User)
    if role:
        query = query.filter(models.User.role == role)
    users = query.order_by(models.User.id).all()
    return users

@router.get("/me", response_model=schemas.UserInDB)
def read_users_me(current_user: schemas.UserInDB = Depends(get_current_user)):
    """Retrieves details of the currently authenticated user."""
    return current_user

@router.get("/my-created", response_model=List[schemas.UserInDB])
def get_my_created_users(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves a list of all explorer users created by the current user.
    Requires CREATOR role.
    """
    if current_user.role != models.UserRole.CREATOR:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to view this resource.")
    
    return current_user.created_users

@router.put("/me", response_model=schemas.UserInDB)
def update_me(
    user_update: schemas.UserMeUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Updates the current user's username, email, or password."""
    update_data = user_update.dict(exclude_unset=True)

    if 'username' in update_data and update_data['username'] != current_user.username:
        # Check if new username is already taken
        existing_user = db.query(models.User).filter(models.User.username == update_data['username']).first()
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
        current_user.username = update_data['username']

    if 'email' in update_data and update_data['email'] != current_user.email:
        # Check if new email is already taken by another user
        existing_user = db.query(models.User).filter(models.User.email == update_data['email']).first()
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        current_user.email = update_data['email']

    if 'password' in update_data and update_data['password']:
        hashed_password = auth.get_password_hash(update_data['password'])
        current_user.hashed_password = hashed_password

    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.put("/{user_id}", response_model=schemas.UserInDB)
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Updates a user's information.
    - Admins can update any user.
    - Creators can only update users they have created.
    """
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")

    # Authorization check
    is_admin = current_user.role == models.UserRole.ADMINISTRATOR
    is_creator_of_user = (current_user.role == models.UserRole.CREATOR and db_user.created_by_id == current_user.id)

    if not (is_admin or is_creator_of_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to update this user.")

    update_data = user_update.dict(exclude_unset=True)

    if 'username' in update_data and update_data['username'] != db_user.username:
        if db.query(models.User).filter(models.User.username == update_data['username']).first():
            raise HTTPException(status_code=400, detail="Username already registered")

    if 'email' in update_data and update_data['email'] != db_user.email:
        existing_user = db.query(models.User).filter(models.User.email == update_data['email']).first()
        if existing_user and existing_user.id != user_id:
            raise HTTPException(status_code=400, detail="Email already registered")

    # Silently ignore role changes from non-admins
    if 'role' in update_data and not is_admin:
        del update_data['role']

    for key, value in update_data.items():
        setattr(db_user, key, value)

    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Deletes a user.
    - **Admins**: Can delete any user. If an admin deletes a `CREATOR`, all associated
      data (including users created by them, their stories, groups, and related
      assessments) will be deleted via database cascade.
    - **Creators**: Can only delete users they have created.
    - **Explorers**: Cannot delete any users.
    """
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")

    # Authorization check
    is_admin = current_user.role == models.UserRole.ADMINISTRATOR
    is_creator_of_user = (current_user.role == models.UserRole.CREATOR and db_user.created_by_id == current_user.id)

    if not (is_admin or is_creator_of_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to delete this user.")

    db.delete(db_user)
    db.commit()
    return
