"""Unit tests for GroqWorkoutClient error and success paths."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from groq import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
)

from groq_client import DEFAULT_SYSTEM_PROMPT, ERROR_MESSAGES, GroqWorkoutClient


def _status_response(status_code: int) -> MagicMock:
    return MagicMock(status_code=status_code, headers={}, request=MagicMock())


def _client() -> GroqWorkoutClient:
    return GroqWorkoutClient(api_key="test-key", model="test-model")


def test_missing_api_key():
    plan, code = GroqWorkoutClient(api_key="").generate_workout_plan("{}")
    assert plan is None
    assert code == "missing_api_key"


def test_missing_api_key_none_from_env():
    with patch("groq_client.os.getenv", return_value=None):
        client = GroqWorkoutClient(api_key=None)
    plan, code = client.generate_workout_plan("{}")
    assert client.api_key is None
    assert plan is None
    assert code == "missing_api_key"


@pytest.mark.parametrize(
    ("exc", "expected_code"),
    [
        (
            AuthenticationError(
                "bad key",
                response=_status_response(401),
                body=None,
            ),
            "auth",
        ),
        (
            RateLimitError(
                "too many",
                response=_status_response(429),
                body=None,
            ),
            "rate_limit",
        ),
        (APITimeoutError(request=MagicMock()), "timeout"),
        (
            APIConnectionError(message="offline", request=MagicMock()),
            "connection",
        ),
        (
            APIError(message="boom", request=MagicMock(), body=None),
            "api",
        ),
        (RuntimeError("weird"), "unexpected"),
    ],
)
def test_api_exceptions_map_to_error_codes(exc, expected_code):
    with patch("groq_client.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.side_effect = exc
        plan, code = _client().generate_workout_plan('{"name":"Test"}')
    assert plan is None
    assert code == expected_code


def test_empty_choices():
    completion = MagicMock()
    completion.choices = []

    with patch("groq_client.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.return_value = completion
        plan, code = _client().generate_workout_plan("{}")

    assert plan is None
    assert code == "empty_choices"


@pytest.mark.parametrize("content", [None, "", "   "])
def test_empty_reply(content):
    choice = MagicMock()
    choice.message.content = content
    completion = MagicMock()
    completion.choices = [choice]

    with patch("groq_client.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.return_value = completion
        plan, code = _client().generate_workout_plan("{}")

    assert plan is None
    assert code == "empty_reply"


def test_success_returns_stripped_plan():
    choice = MagicMock()
    choice.message.content = "  Day 1: Squats  "
    completion = MagicMock()
    completion.choices = [choice]

    with patch("groq_client.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.return_value = completion
        plan, code = _client().generate_workout_plan('{"name":"Niketha"}')

    assert plan == "Day 1: Squats"
    assert code is None
    mock_groq.return_value.chat.completions.create.assert_called_once()


def test_message_for_known_and_unknown_codes():
    client = GroqWorkoutClient(api_key="x")
    assert client.message_for("rate_limit") == ERROR_MESSAGES["rate_limit"]
    assert client.message_for("not_a_real_code") == ERROR_MESSAGES["unexpected"]
    assert client.message_for(None) == ERROR_MESSAGES["unexpected"]


def test_default_prompt_has_strict_rules_and_layout():
    assert "days_available" in DEFAULT_SYSTEM_PROMPT
    assert "equipment_access" in DEFAULT_SYSTEM_PROMPT
    assert "injuries" in DEFAULT_SYSTEM_PROMPT
    assert "Sets" in DEFAULT_SYSTEM_PROMPT
    assert "Reps" in DEFAULT_SYSTEM_PROMPT
    assert "Rest" in DEFAULT_SYSTEM_PROMPT


def test_create_called_with_expected_args():
    choice = MagicMock()
    choice.message.content = "plan"
    completion = MagicMock()
    completion.choices = [choice]

    with patch("groq_client.Groq") as mock_groq:
        mock_groq.return_value.chat.completions.create.return_value = completion
        client = GroqWorkoutClient(
            api_key="k",
            model="my-model",
            system_prompt="Be brief.",
        )
        client.generate_workout_plan('{"x":1}')

    kwargs = mock_groq.return_value.chat.completions.create.call_args.kwargs
    assert kwargs["model"] == "my-model"
    assert kwargs["temperature"] == 0.8
    assert kwargs["max_tokens"] == 5000
    assert kwargs["messages"][0] == {"role": "system", "content": "Be brief."}
    assert kwargs["messages"][1] == {"role": "user", "content": '{"x":1}'}
