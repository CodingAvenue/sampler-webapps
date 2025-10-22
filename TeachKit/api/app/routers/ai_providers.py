from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas
from ..database import get_db
from ..dependencies import get_current_admin

router = APIRouter(
    prefix="/ai-providers",
    tags=["AI Providers"],
    dependencies=[Depends(get_current_admin)],
)

def _handle_default_endpoint(db: Session, endpoint_to_set: models.AIEndpoint):
    """
    If endpoint_to_set is marked as default, ensure it's the only one.
    """
    if endpoint_to_set.is_default:
        current_default = db.query(models.AIEndpoint).filter(
            models.AIEndpoint.is_default == True,
            models.AIEndpoint.id != endpoint_to_set.id
        ).first()
        if current_default:
            current_default.is_default = False
            db.add(current_default)

@router.post("/", response_model=schemas.AIEndpoint, status_code=status.HTTP_201_CREATED)
def create_ai_endpoint(
    endpoint: schemas.AIEndpointCreate,
    db: Session = Depends(get_db)
):
    """
    Creates a new AI service endpoint. Only accessible by administrators.
    If `is_default` is true, any other existing default will be unset.
    """

    existing_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.name == endpoint.name).first()
    if existing_endpoint:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An AI endpoint with this name already exists.")

    db_endpoint = models.AIEndpoint(**endpoint.dict())

    _handle_default_endpoint(db, db_endpoint)

    db.add(db_endpoint)
    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint

@router.get("/", response_model=List[schemas.AIEndpoint])
def get_ai_endpoints(db: Session = Depends(get_db)):
    """
    Retrieves a list of all AI service endpoints. Only accessible by administrators.
    """
    return db.query(models.AIEndpoint).order_by(models.AIEndpoint.id).all()

@router.get("/{endpoint_id}", response_model=schemas.AIEndpoint)
def get_ai_endpoint(endpoint_id: int, db: Session = Depends(get_db)):
    """
    Retrieves a specific AI service endpoint by its ID. Only accessible by administrators.
    """
    db_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == endpoint_id).first()
    if db_endpoint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI endpoint not found.")
    return db_endpoint

@router.put("/{endpoint_id}", response_model=schemas.AIEndpoint)
def update_ai_endpoint(
    endpoint_id: int,
    endpoint_update: schemas.AIEndpointUpdate,
    db: Session = Depends(get_db)
):
    """
    Updates an AI service endpoint. Only accessible by administrators.
    If `is_default` is true, any other existing default will be unset.
    """
    db_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == endpoint_id).first()
    if db_endpoint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI endpoint not found.")

    update_data = endpoint_update.dict(exclude_unset=True)

    if 'name' in update_data and update_data['name'] != db_endpoint.name:
        existing = db.query(models.AIEndpoint).filter(models.AIEndpoint.name == update_data['name']).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="An AI endpoint with this name already exists.")

    for key, value in update_data.items():
        setattr(db_endpoint, key, value)

    _handle_default_endpoint(db, db_endpoint)

    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint

@router.delete("/{endpoint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ai_endpoint(endpoint_id: int, db: Session = Depends(get_db)):
    """
    Deletes an AI service endpoint. Only accessible by administrators.
    """
    db_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == endpoint_id).first()
    if db_endpoint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI endpoint not found.")

    db.delete(db_endpoint)
    db.commit()
    return

@router.post("/{endpoint_id}/set-default", response_model=schemas.AIEndpoint)
def set_default_ai_endpoint(
    endpoint_id: int,
    db: Session = Depends(get_db)
):
    """
    Sets a specific AI endpoint as the system-wide default.
    Any other endpoint currently set as default will be unset.
    Only accessible by administrators.
    """
    db_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == endpoint_id).first()
    if db_endpoint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI endpoint not found.")

    if db_endpoint.is_default:
        return db_endpoint

    db_endpoint.is_default = True
    _handle_default_endpoint(db, db_endpoint)

    db.commit()
    db.refresh(db_endpoint)
    return db_endpoint

@router.post("/assign-user", response_model=schemas.UserInDB)
def assign_ai_provider_to_user(
    assignment: schemas.AIProviderUserAssignment,
    db: Session = Depends(get_db)
):
    """
    Assigns an AI provider to a specific user. Only accessible by administrators.
    If the user already has a provider, it will be replaced.
    """
    # Find the user
    user = db.query(models.User).filter(models.User.id == assignment.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    # Find the AI endpoint
    endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.id == assignment.endpoint_id).first()
    if not endpoint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="AI endpoint not found.")

    # The current implementation in get_ai_endpoint only uses the first assigned provider.
    # To avoid confusion, we'll clear existing assignments and ensure only one is present.
    user.ai_endpoints.clear()

    # Assign the new endpoint
    user.ai_endpoints.append(endpoint)

    db.commit()
    db.refresh(user)

    return user