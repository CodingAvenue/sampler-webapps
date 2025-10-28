import json
import httpx
import asyncio
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from .. import models

class Question(BaseModel):
    question_text: str
    choices: Optional[List[str]] = None
    correct_answer_index: Optional[int] = None

def get_ai_endpoint(db: Session, user: Optional[models.User] = None) -> models.AIEndpoint:
    """
    Determines the AI endpoint to use based on user assignment or system default.
    - Prioritizes the first endpoint assigned to the user.
    - Falls back to the system-wide default endpoint if no user-specific one is found.
    - If none are found, raises a ValueError.
    """
    if user and user.ai_endpoints:
        return user.ai_endpoints[0]

    default_endpoint = db.query(models.AIEndpoint).filter(models.AIEndpoint.is_default == True).first()
    if default_endpoint:
        return default_endpoint

    raise ValueError("No AI endpoint configured. Please assign one to the user or set a default AI endpoint in the database.")


async def _call_ai_service(
    prompt: str,
    endpoint: models.AIEndpoint,
    retries: int = 3,
    backoff_factor: float = 0.5
) -> Dict[str, Any]:
    """
    A generic helper to call the external AI service with a given prompt,
    with added resilience through retries on transient errors.
    """
    last_exception = None

    headers = {}
    if endpoint.additional_data and "custom_headers" in endpoint.additional_data:
        # Make a copy to avoid modifying the original data
        headers = endpoint.additional_data["custom_headers"].copy()
        if endpoint.api_key:
            # Replace placeholder in custom headers if it exists
            for key, value in headers.items():
                if isinstance(value, str) and "{api_key}" in value:
                    headers[key] = value.replace("{api_key}", endpoint.api_key)
    elif endpoint.api_key:
        # Fallback to default Bearer token authentication
        headers["Authorization"] = f"Bearer {endpoint.api_key}"

    for attempt in range(retries):
        try:
            # --- Payload Construction ---
            # Check for a custom payload structure in additional_data
            if endpoint.additional_data and "payload_template" in endpoint.additional_data:
                # Use the template from additional_data, substituting placeholders
                template_str = json.dumps(endpoint.additional_data["payload_template"])
                
                # Replace placeholders for prompt and model
                # We escape the prompt to ensure it's a valid JSON string literal
                template_str = template_str.replace("{prompt}", json.dumps(prompt)[1:-1])
                template_str = template_str.replace("{model}", endpoint.model)
                
                payload = json.loads(template_str)
            else:
                # Default payload for providers like Ollama's /api/generate
                payload = {
                    "model": endpoint.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }

            # Increased timeout to handle potentially long-running AI generation
            async with httpx.AsyncClient(timeout=60.0, headers=headers) as client:
                port_part = f":{endpoint.port}" if endpoint.port else ""
                api_url = f"https://{endpoint.host}{port_part}{endpoint.api_endpoint}" if endpoint.port == 0 else f"http://{endpoint.host}{port_part}{endpoint.api_endpoint}"

                response = await client.post(api_url, json=payload) # Headers are now part of the client
                response.raise_for_status()
                data = response.json()

                # --- Response Parsing ---
                # The location of the JSON string in the response can vary between providers.
                # We use `additional_data.response_data_path` to find it.
                # Example for Anthropic: ["content", 0, "text"]
                # Example for Ollama: ["response"]
                response_str = "{}"
                if endpoint.additional_data and "response_data_path" in endpoint.additional_data:
                    path = endpoint.additional_data["response_data_path"]
                    temp_data = data
                    try:
                        for key in path:
                            temp_data = temp_data[key]
                        if isinstance(temp_data, str):
                            # 1. Remove newlines
                            cleaned_str = temp_data.replace('\n', '')
                            # 2. Find the first '{'
                            start_index = cleaned_str.find('{')
                            # 3. Find the last '}'
                            end_index = cleaned_str.rfind('}')
                            if start_index != -1 and end_index != -1 and end_index > start_index:
                                response_str = cleaned_str[start_index:end_index+1]
                            else:
                                response_str = temp_data # Fallback to original if slicing fails
                    except (KeyError, IndexError, TypeError):
                        # If path is invalid, we'll fall through and raise an error later
                        pass
                else:
                    # Default behavior for providers like Ollama
                    response_str = data.get("response", "{}")
                return json.loads(response_str) # This will raise JSONDecodeError if response_str is not valid JSON

        except httpx.RequestError as e:
            last_exception = ConnectionError(f"Failed to connect to AI service: {e}")
        except httpx.HTTPStatusError as e:
            # Retry on 5xx server errors, but fail immediately on 4xx client errors
            if e.response.status_code >= 500:
                last_exception = ValueError(f"AI service returned a server error: {e.response.status_code} - {e.response.text}")
            else:
                raise ValueError(f"AI service returned a client error: {e.response.status_code} - {e.response.text}")
        except (ValueError, KeyError, json.JSONDecodeError) as e:
            # Do not retry on malformed responses, as it's likely a persistent issue with the prompt or AI model config
            raise ValueError(f"Invalid response from AI service: {e}")

        if attempt < retries - 1:
            await asyncio.sleep(backoff_factor * (2 ** attempt))

    raise last_exception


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
    endpoint: Optional[models.AIEndpoint] = None,
    focus_words: Optional[List[str]] = None,
    grade_level: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Dispatches to the correct question generation function based on question_type.
    """
    if not endpoint:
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
