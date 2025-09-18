import json
import httpx
from typing import List, Optional

from ..config import settings

AI_API_URL = f"http://{settings.ai_host}:{settings.ai_port}{settings.ai_api_endpoint}"
AI_MODEL = settings.ai_model


async def generate_questions_from_text(text: str, limit: int, focus_words: Optional[List[str]] = None, grade_level: Optional[str] = None) -> List[str]:
    """
    Calls the external AI service to generate questions for the given text.
    """
    # Increased timeout to handle potentially long-running AI generation
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            # Build prompt constraints
            grade_level_constraint = ''
            focus_word_constraint = ''

            if focus_words:
                focus_word_constraint = f"Focus on: {', '.join(focus_words)}."
            if grade_level:
                grade_level_constraint = f"for students in grade {grade_level}"

            # The prompt is structured to guide the model to return the desired JSON format.
            prompt = (
                f"Based on the following text, list {limit} insightful questions {grade_level_constraint}. {focus_word_constraint} "
                "Return only a JSON object with a single key 'questions' which contains list of questions as an array. "
                f"Text: {text}"
            )

            payload = {
                "model": AI_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }

            print(AI_API_URL, payload)  # Debugging line to check URL and payload

            response = await client.post(AI_API_URL, json=payload)

            # Debugging: Dump the status and raw text of the response
            print(f"AI Service Response Status: {response.status_code}")
            print(f"AI Service Response Body: {response.text}")

            response.raise_for_status()
            data = response.json()


            # When using format: "json", Ollama returns a JSON string in the 'response' field.
            # This string needs to be parsed.
            response_str = data.get("response", "{}")
            response_data = json.loads(response_str)

            if "questions" not in response_data or not isinstance(response_data["questions"], list):
                raise ValueError("Invalid response format from AI service: 'questions' key not found or not a list.")
            return response_data["questions"]
        except httpx.RequestError as e:
            # Debugging: Log the specific request error
            print(f"AI Service Request Error: Failed to connect to {e.request.url!r}.")
            print(f"Error details: {e}")
            raise ConnectionError(f"Failed to connect to AI service: {e}")
        except httpx.HTTPStatusError as e:
            raise ValueError(f"AI service returned an error: {e.response.status_code} - {e.response.text}")
        except (ValueError, KeyError, json.JSONDecodeError) as e:
            raise ValueError(f"Invalid response from AI service: {e}")
