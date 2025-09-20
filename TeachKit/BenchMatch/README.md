# BenchMatch: AI-Powered Common Core Standard Classifier

This project provides a REST API to classify educational questions according to the Common Core Standards.

## Project Structure

```
.gitignore
Dockerfile
README.md
requirements.txt
data/
src/
__init__.py
config.py
main.py
model.py
preprocessing.py
server.py
tests/
__init__.py
test_model.py
test_preprocessing.py
```

## Setup and Usage

### Building the Docker Image

```bash
docker build -t benchmatch .
```

### Running the API Server

```bash
docker run -p 8000:8000 benchmatch
```

### Training the Model

To retrain the model, you can run the training script within the container:

```bash
docker run -v $(pwd)/data:/app/data -v $(pwd)/models:/app/models benchmatch python src/main.py
```

(Note: The `models` directory will be created to store the trained model files.)

## API Endpoints

- **POST /predict/**: Classifies a given question.
  - **Request Body**: `{"question": "Your question here..."}`
  - **Response**: `{"question": "...", "standards": ["standard1", "standard2"]}`
