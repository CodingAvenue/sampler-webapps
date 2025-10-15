from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import auth, users, readability, ai, stories, assessments, ai_providers, reviews, groups

# Initialize the FastAPI application
app = FastAPI()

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
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(readability.router)
app.include_router(stories.router)
app.include_router(ai.router)
app.include_router(assessments.router)
app.include_router(ai_providers.router)
app.include_router(reviews.router)
app.include_router(groups.router)

@app.get("/")
def read_root():
    """A simple root endpoint to confirm the API is running."""
    return {"message": "Welcome to the TeachKit API"}
