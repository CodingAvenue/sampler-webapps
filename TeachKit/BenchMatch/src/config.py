from pathlib import Path

# Directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

# Data files
TRAINING_DATA_FILE = DATA_DIR / "training_data.csv"

# Model files
MODEL_FILE = MODELS_DIR / "model.joblib"
VECTORIZER_FILE = MODELS_DIR / "vectorizer.joblib"
LABEL_ENCODER_FILE = MODELS_DIR / "label_encoder.joblib"

SAVED_TRAINING_DATA_FILE = MODELS_DIR / "trained_data.csv"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
