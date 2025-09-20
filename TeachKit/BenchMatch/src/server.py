from fastapi import FastAPI
from pydantic import BaseModel

from .model import Model

app = FastAPI()

# Load the model at startup
# This will fail if the model doesn't exist yet. 
# Run the training first (python src/main.py)
try:
    model = Model.load()
except FileNotFoundError:
    model = None

class PredictionRequest(BaseModel):
    question: str

class PredictionResponse(BaseModel):
    question: str
    standards: list[str]

@app.get("/")
def read_root():
    return {"message": "BenchMatch API is running."}

@app.post("/predict/", response_model=PredictionResponse)
def predict(request: PredictionRequest):
    if model is None:
        return {"error": "Model not trained. Please train the model before using the API."}
    
    standards = list(model.predict(request.question))
    return {"question": request.question, "standards": standards}
