import textstat
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from . import models, schemas, auth
from .database import get_db
from typing import List

# Initialize the FastAPI application
app = FastAPI()

# OAuth2 scheme for JWT token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# Dependency to get the current user from the JWT token
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Retrieves the current user from the JWT token."""
    username = auth.decode_access_token(token)
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

# Dependency to ensure the current user is an admin
def get_current_admin(current_user: schemas.UserInDB = Depends(get_current_user)):
    """Ensures the authenticated user has admin privileges."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action",
        )
    return current_user

### API Endpoints ###

# User Authentication
@app.post("/auth/login", response_model=schemas.Token)
def login_for_access_token(form_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    """Logs in a user and returns a JWT access token."""
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# User CRUD (Admin Only)
@app.post("/users/", response_model=schemas.UserInDB, status_code=status.HTTP_201_CREATED)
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

@app.get("/users/", response_model=List[schemas.UserInDB])
def get_users(db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Retrieves a list of all users (admin access required)."""
    users = db.query(models.User).all()
    return users

@app.get("/users/me", response_model=schemas.UserInDB)
def read_users_me(current_user: schemas.UserInDB = Depends(get_current_user)):
    """Retrieves details of the currently authenticated user."""
    return current_user

@app.put("/users/{user_id}", response_model=schemas.UserInDB)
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

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db), admin: schemas.UserInDB = Depends(get_current_admin)):
    """Deletes a user (admin access required)."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    db.commit()
    return

# Readability Score Endpoint
@app.post("/score/", response_model=schemas.TextSubmissionResponse)
def get_readability_score(
    text_request: schemas.TextSubmissionRequest,
    db: Session = Depends(get_db),
    current_user: schemas.UserInDB = Depends(get_current_user) # Requires user to be authenticated
):
    """Calculates all readability scores for a text and saves the submission."""
    try:
        # Calculate all the readability scores
        fk_grade = textstat.flesch_kincaid_grade(text_request.text)
        fre_score = textstat.flesch_reading_ease(text_request.text)
        gunning_fog = textstat.gunning_fog(text_request.text)
        ari = textstat.automated_readability_index(text_request.text)
        smog = textstat.smog_index(text_request.text)
        coleman_liau = textstat.coleman_liau_index(text_request.text)

        # Save all the scores to the database
        db_submission = models.TextSubmission(
            text_content=text_request.text,
            flesch_kincaid_grade=fk_grade,
            flesch_reading_ease=fre_score,
            gunning_fog_index=gunning_fog,
            automated_readability_index=ari,
            smog_grade_level=smog,
            coleman_liau_index=coleman_liau,
            user_id=current_user.id
        )
        db.add(db_submission)
        db.commit()
        db.refresh(db_submission)

        return {
            "scores": {
                "flesch_kincaid_grade": round(fk_grade, 2),
                "flesch_reading_ease": round(fre_score, 2),
                "gunning_fog_index": round(gunning_fog, 2),
                "automated_readability_index": round(ari, 2),
                "smog_grade_level": round(smog, 2),
                "coleman_liau_index": round(coleman_liau, 2),
            },
            "message": f"All readability scores for your text have been saved as submission #{db_submission.id}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
