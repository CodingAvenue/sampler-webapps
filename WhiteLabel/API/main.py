from fastapi import FastAPI, Depends, HTTPException, status, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Annotated, List

from datetime import timedelta, datetime, timezone

from sqlalchemy.orm import Session

from app.schemas import (
    User, UserRole,
)
from app import models # To query User ORM model
from app.database import get_db # Dependency to get DB session
from app.user_auth import (
    get_current_active_user,
    create_access_token,
    verify_password,
    # get_user and fake_users_db removed as we now use the database
    get_user_from_db, # Import the database-aware user fetching function
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ACCESS_TOKEN_COOKIE_NAME,
)

# --- Pydantic Models ---
class LoginRequest(BaseModel):
    """Request model for login with username and password."""
    username: str
    password: str


# --- FastAPI App Initialization ---
app = FastAPI(
    title="SnackPack FastAPI",
    description="SnackPack API Server",
    version="0.0.1",
)

# --- CORS Middleware ---
# WARNING: Allowing all origins ("*") is permissive.
# For production, you should restrict this to specific origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4321"],  # Allow origin from this list
    allow_credentials=True, # Allows cookies to be included in cross-origin requests
    allow_methods=["*"],  # Allows all methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers
)


@app.post("/api/token", tags=["Authentication"])
async def login_for_access_token(
    response: Response,
    login_request: LoginRequest,
    db: Session = Depends(get_db) # Inject database session
):
    """
    Login endpoint. Takes username and password from a JSON request body.
    If credentials are correct, it creates a JWT and sets it
    in an HTTP-only cookie in the response.
    """
    # Fetch user from the database
    user_orm = get_user_from_db(db, login_request.username)

    if not user_orm or not verify_password(login_request.password, user_orm.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_orm.username}, expires_delta=access_token_expires
    )

    # Set the token in an HTTP-Only cookie
    response.set_cookie(
        key=ACCESS_TOKEN_COOKIE_NAME,
        value=access_token,
        httponly=True,  # Prevents JavaScript from accessing the cookie
        samesite="lax", # Helps mitigate CSRF attacks
        secure=True, # Should be True in production (requires HTTPS)
        max_age=int(access_token_expires.total_seconds())
    )
    return {"message": "Login successful"}

@app.post("/api/logout", tags=["Authentication"])
async def logout(response: Response):
    """
    Logout endpoint. Clears the access token cookie.
    """
    response.delete_cookie(ACCESS_TOKEN_COOKIE_NAME, httponly=True, samesite="lax", secure=True)
    return {"message": "Logout successful"}


@app.get("/api/users/me", response_model=User, tags=["Users"])
async def read_users_me(
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    """
    A protected endpoint that returns the current user's information.
    The `Depends(get_current_active_user)` ensures that only authenticated
    and active users can access this.
    """
    return current_user

@app.get("/api/users", response_model=List[User], tags=["Users"])
async def read_users(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db) # Inject database session
):
    """
    Retrieve all non-deleted users.
    Only accessible by authenticated and active users.
    This endpoint demonstrates returning a list of users,
    ensuring sensitive information like passwords is not exposed.
    FastAPI will automatically convert ORM models to Pydantic schemas.
    """
    db_users = db.query(models.User).filter(models.User.deleted_at.is_(None)).all()
    return db_users

@app.delete("/api/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Users"])
async def soft_delete_user(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
):
    """
    Soft-delete a user by setting the 'deleted_at' timestamp.

    This action is restricted to users with ADMIN or SUPER_ADMIN roles.
    An admin cannot delete another admin or a super admin.
    A user cannot delete themselves with this endpoint.
    The endpoint is idempotent: calling it multiple times on a deleted user
    will not change the state or result in an error.
    """
    # Authorization check: Only admins and super admins can delete users
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete users."
        )

    # Prevent users from deleting themselves via this endpoint
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Users cannot delete themselves via this endpoint."
        )

    user_to_delete = db.query(models.User).filter(models.User.id == user_id).first()

    if not user_to_delete:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id {user_id} not found")

    # Prevent an ADMIN from deleting another ADMIN or a SUPER_ADMIN
    if current_user.role == UserRole.ADMIN and user_to_delete.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admins cannot delete other admins or super admins."
        )

    if user_to_delete.deleted_at is None:
        user_to_delete.deleted_at = datetime.now(timezone.utc)
        db.commit()

@app.get("/api/", tags=["Root"])
async def read_root():
    """
    Root endpoint. Provides information on how to use the API.
    """
    return {
        "message": "Welcome to the FastAPI HTTP-Only Cookie Auth API!",
        "docs_url": app.docs_url, # Use app.docs_url to be dynamic
        "description": "Navigate to /docs to try the interactive API documentation.",
        # "test_user" info removed as fake_users_db is no longer used.
    }
