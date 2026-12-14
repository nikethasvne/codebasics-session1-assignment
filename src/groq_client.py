"""Groq LLM wrapper for workout-plan generation."""

from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from groq import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    Groq,
    RateLimitError,
)

load_dotenv()

logger = logging.getLogger(__name__)

ERROR_MESSAGES: dict[str, str] = {
    "missing_api_key": "GROQ_API_KEY is not configured. Add it to your .env file.",
    "auth": "Invalid Groq API key. Check GROQ_API_KEY and try again.",
    "rate_limit": "Groq rate limit reached. Please wait a moment and try again.",
    "timeout": "The Groq request timed out. Please try again.",
    "connection": "Could not connect to Groq. Check your network and try again.",
    "api": "Groq returned an API error. Please try again later.",
    "empty_choices": "Groq returned no plan choices. Please try again.",
    "empty_reply": "Groq returned an empty workout plan. Please try again.",
    "unexpected": "Sorry, something went wrong. Please try again later.",
}

DEFAULT_SYSTEM_PROMPT = (
    "You are a workout planner. Generate a practical workout plan "
    "from the user's JSON profile. Respect their injuries, equipment, "
    "location, experience, goal, and days available."
)


class GroqWorkoutClient:
    """Thin wrapper around the Groq chat completions API."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        system_prompt: str = DEFAULT_SYSTEM_PROMPT,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.getenv("GROQ_API_KEY")
        self.model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        self.system_prompt = system_prompt

    def message_for(self, error_code: str | None) -> str:
        """Map an error code to a user-facing message."""
        if not error_code:
            return ERROR_MESSAGES["unexpected"]
        return ERROR_MESSAGES.get(error_code, ERROR_MESSAGES["unexpected"])

    def generate_workout_plan(self, profile_json: str) -> tuple[str | None, str | None]:
        """Generate a workout plan from a JSON profile string.

        Returns:
            (plan, error_code): plan on success; otherwise None with an error_code.
        """
        if not self.api_key:
            logger.error("Missing GROQ_API_KEY in environment")
            return None, "missing_api_key"

        client = Groq(api_key=self.api_key)
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": profile_json},
        ]

        try:
            completion = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.8,
                max_tokens=5000,
            )
        except AuthenticationError as e:
            logger.error("Invalid API key: %s", e)
            return None, "auth"
        except RateLimitError as e:
            logger.error("Rate limit: %s", e)
            return None, "rate_limit"
        except APITimeoutError as e:
            logger.error("Timeout: %s", e)
            return None, "timeout"
        except APIConnectionError as e:
            logger.error("Connection error: %s", e)
            return None, "connection"
        except APIError as e:
            logger.error("API error: %s", e)
            return None, "api"
        except Exception as e:
            logger.exception("Unexpected Groq failure: %s", e)
            return None, "unexpected"

        if not completion.choices:
            logger.error("Groq response had no choices")
            return None, "empty_choices"

        workout_plan = completion.choices[0].message.content
        if not workout_plan or not str(workout_plan).strip():
            logger.error("No workout plan generated")
            return None, "empty_reply"

        return workout_plan.strip(), None
