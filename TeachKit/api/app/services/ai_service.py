import json
import httpx
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from ..config import settings
from .. import models

class Question(BaseModel):
    question_text: str
    choices: Optional[List[str]] = None
    correct_answer_index: Optional[int] = None

def get_ai_endpoint(db: Session, user: Optional[models.User] = None) -> models.AIEndpoint:
    """
    Determines the AI endpoint to use based on user assignment or system default.
    - Prioritizes the first endpoint assigned to the user.
    - Falls back to the system-wide default endpoint.
    - As a final fallback, uses configuration from the environment (`.env` file).
    - If none are found, raises a ValueError.
    """
    if user and user.ai_endpoints:
        return user.ai_endpoints[0]

    default_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.is_default == True).first()
    if default_endpoint:
        return default_endpoint

    # Fallback to .env settings if no DB configuration is found
    if all([settings.ai_host, settings.ai_port, settings.ai_model, settings.ai_api_endpoint]):
        return models.AIEndpoint(
            name="Default from .env",
            host=settings.ai_host,
            port=settings.ai_port,
            model=settings.ai_model,
            api_endpoint=settings.ai_api_endpoint
        )

    raise ValueError("No AI endpoint configured. Please assign one to the user, set a default AI endpoint in the database, or configure it in your .env file.")


async def _call_ai_service(
    prompt: str,
    endpoint: models.AIEndpoint
) -> Dict[str, Any]:
    """
    A generic helper to call the external AI service with a given prompt.
    """
    # Increased timeout to handle potentially long-running AI generation
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            payload = {
                "model": endpoint.model,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }
            api_url = f"http://{endpoint.host}:{endpoint.port}{endpoint.api_endpoint}"
            response = await client.post(api_url, json=payload)
            response.raise_for_status()
            data = response.json()

            # When using format: "json", Ollama returns a JSON string in the 'response' field.
            # This string needs to be parsed.
            response_str = data.get("response", "{}")
            return json.loads(response_str)
        except httpx.RequestError as e:
            raise ConnectionError(f"Failed to connect to AI service: {e}")
        except httpx.HTTPStatusError as e:
            raise ValueError(f"AI service returned an error: {e.response.status_code} - {e.response.text}")
        except (ValueError, KeyError, json.JSONDecodeError) as e:
            raise ValueError(f"Invalid response from AI service: {e}")


async def generate_short_answer_questions(
    text: str,
    limit: int,
    endpoint: models.AIEndpoint,
    focus_words: Optional[List[str]] = None,
    grade_level: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Generates 'Short Answer' style questions for the given text.
    """
    grade_level_constraint = f"for students in {grade_level}" if grade_level else ""
    focus_word_constraint = f"Focus on these keywords: {', '.join(focus_words)}." if focus_words else ""

    prompt = (
        f"Based on the following text, generate {limit} insightful short-answer questions {grade_level_constraint}. "
        f"{focus_word_constraint} "
        "Return ONLY a JSON object with a single key 'questions' which contains a list of the question strings. "
        f"Text: {text}"
    )

    response_data = await _call_ai_service(prompt, endpoint)

    if "questions" not in response_data or not isinstance(response_data["questions"], list):
        raise ValueError("Invalid response format from AI service: 'questions' key not found or not a list.")

    return [{"question_text": q} for q in response_data["questions"]]


async def generate_multiple_choice_questions(
    text: str,
    limit: int,
    endpoint: models.AIEndpoint,
    num_choices: int = 4,
    focus_words: Optional[List[str]] = None,
    grade_level: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Generates 'Multiple Choice' style questions for the given text.
    """
    grade_level_constraint = f"for students in {grade_level}" if grade_level else ""
    focus_word_constraint = f"Focus on these keywords: {', '.join(focus_words)}." if focus_words else ""

    prompt = (
        f"Based on the following text, generate {limit} insightful multiple-choice questions {grade_level_constraint}. "
        f"{focus_word_constraint} "
        f"Each question must have {num_choices} choices, with one being the correct answer. {focus_word_constraint} "
        "Return ONLY a JSON object with a single key 'questions' which contains a list of question objects. "
        "Each object in the list must have three keys: "
        "1. 'question_text' (string), "
        "2. 'choices' (a list of strings), "
        "3. 'correct_answer_index' (the index of the correct choice). "
        f"Text: {text}"
    )

    response_data = await _call_ai_service(prompt, endpoint)

    if "questions" not in response_data or not isinstance(response_data["questions"], list):
        raise ValueError("Invalid response format from AI service: 'questions' key not found or not a list.")

    # Basic validation of the structure of each question object
    try:
        validated_questions = [Question(**q).dict() for q in response_data["questions"]]
        return validated_questions
    except ValidationError as e:
        raise ValueError(f"Invalid multiple-choice question format received from AI: {e}")

async def generate_questions(
    text: str,
    question_type: str,
    limit: int,
    db: Session,
    user: Optional[models.User] = None,
    focus_words: Optional[List[str]] = None,
    grade_level: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Dispatches to the correct question generation function based on question_type.
    """
    endpoint = get_ai_endpoint(db, user)

    if question_type == "short_answer":
        return await generate_short_answer_questions(text, limit, endpoint, focus_words, grade_level)
    elif question_type == "multiple_choice":
        return await generate_multiple_choice_questions(text, limit, endpoint, focus_words=focus_words, grade_level=grade_level)
    else:
        raise ValueError(f"Unsupported question type: {question_type}")


# For backward compatibility, you can alias the old function name.
# This can be removed once all calling code is updated.
generate_questions_from_text = generate_questions
