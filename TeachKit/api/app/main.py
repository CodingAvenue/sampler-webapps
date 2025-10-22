from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, users, readability, ai, stories, assessments, ai_providers, reviews, groups

# Initialize the FastAPI application
app = FastAPI()

# Create a router to prefix all API routes
api_router = APIRouter(prefix="/api")

# --- CORS Middleware ---
# This allows the frontend to communicate with the API.
# In a production environment, you should restrict the origins to your frontend's domain.
# For example: origins=["https://your-frontend-app.com"]
origins = [
    "*"  # Allows all origins for development purposes
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)

# Include the routers from the different modules
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(readability.router)
api_router.include_router(stories.router)
api_router.include_router(ai.router)
api_router.include_router(assessments.router)
api_router.include_router(ai_providers.router)
api_router.include_router(reviews.router)
api_router.include_router(groups.router)

app.include_router(api_router)

@app.get("/")
def read_root():
    """A simple root endpoint to confirm the API is running."""
    return {"message": "Welcome to the TeachKit API"}
