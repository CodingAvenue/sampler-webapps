from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/groups",
    tags=["Groups"],
)

def get_group_for_owner_or_admin(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
) -> models.Group:
    """
    Dependency to get a group and verify the current user is the owner or an admin.
    """
    group = db.query(models.Group).filter(models.Group.id == group_id).first()
    if not group:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Group not found")

    if group.owner_id != current_user.id and current_user.role != models.UserRole.ADMINISTRATOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to manage this group"
        )
    return group

@router.post("/", response_model=schemas.Group, status_code=status.HTTP_201_CREATED)
def create_group(
    group_create: schemas.GroupCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Creates a new group. Requires ADMIN or CREATOR role. The creator becomes the owner."""
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only administrators or creators can create groups.")
    
    existing_group = db.query(models.Group).filter(models.Group.name == group_create.name).first()
    if existing_group:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A group with this name already exists.")

    db_group = models.Group(**group_create.dict(), owner_id=current_user.id)
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group

@router.get("/", response_model=List[schemas.Group])
def get_all_groups(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """Retrieves all groups. Requires ADMIN or CREATOR role."""
    if current_user.role not in [models.UserRole.ADMINISTRATOR, models.UserRole.CREATOR]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to view groups.")
    return db.query(models.Group).order_by(models.Group.name).all()

@router.get("/{group_id}", response_model=schemas.Group)
def get_group(group: models.Group = Depends(get_group_for_owner_or_admin)):
    """Retrieves a specific group by its ID. Requires owner or admin access."""
    return group

@router.put("/{group_id}", response_model=schemas.Group)
def update_group(
    group_update: schemas.GroupUpdate,
    group: models.Group = Depends(get_group_for_owner_or_admin),
    db: Session = Depends(get_db)
):
    """Updates a group's details. Requires owner or admin access."""
    update_data = group_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(group, key, value)
    db.commit()
    db.refresh(group)
    return group

@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(
    group: models.Group = Depends(get_group_for_owner_or_admin),
    db: Session = Depends(get_db)
):
    """Deletes a group. Requires owner or admin access."""
    db.delete(group)
    db.commit()
    return

@router.post("/{group_id}/users/{user_id}", response_model=schemas.Group)
def add_user_to_group(
    user_id: int,
    group: models.Group = Depends(get_group_for_owner_or_admin),
    db: Session = Depends(get_db)
):
    """Adds a user to a group. Requires owner or admin access."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    if user not in group.users:
        group.users.append(user)
        db.commit()
        db.refresh(group)
    
    return group

@router.delete("/{group_id}/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_user_from_group(
    user_id: int,
    group: models.Group = Depends(get_group_for_owner_or_admin),
    db: Session = Depends(get_db)
):
    """Removes a user from a group. Requires owner or admin access."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user in group.users:
        group.users.remove(user)
        db.commit()
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User is not in this group")
    
    return

@router.get("/{group_id}/users", response_model=List[schemas.User])
def get_group_members(
    group: models.Group = Depends(get_group_for_owner_or_admin)
):
    """Retrieves all users in a group. Requires owner or admin access."""
    return group.users