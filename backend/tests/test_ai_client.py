import json
from unittest.mock import MagicMock, patch
import pytest

from app.ai.base import AIServiceError, AIValidationError
from app.ai.gemini_client import GeminiClient
from app.schemas.plan import Roadmap


SAMPLE_ROADMAP_DICT = {
    "summary": "Tailored 12-week roadmap for a college student moving into web development.",
    "total_weeks": 12,
    "phases": [
        {
            "name": "Phase 1: Backend Architecture",
            "goal": "Build robust REST APIs with FastAPI and relational databases.",
            "weeks": [1, 2, 3, 4],
            "steps": [
                {
                    "title": "Design API Data Models",
                    "description": "Define SQLAlchemy 2.0 mapped models and configure Alembic migrations.",
                    "estimated_hours": 6,
                    "type": "learn",
                },
                {
                    "title": "Implement JWT Security",
                    "description": "Construct bcrypt password hashing and token authentication dependencies.",
                    "estimated_hours": 8,
                    "type": "practice",
                },
            ],
        }
    ],
}


def test_gemini_client_missing_api_key_raises_service_error():
    client = GeminiClient(api_key="", model="gemini-2.5-flash")
    with pytest.raises(AIServiceError) as exc_info:
        client.generate_structured(
            system_prompt="sys",
            user_prompt="user",
            response_schema=Roadmap,
        )
    assert "GEMINI_API_KEY is not configured" in str(exc_info.value)


@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_successful_generation(mock_get_sdk):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    mock_response = MagicMock()
    mock_response.text = json.dumps(SAMPLE_ROADMAP_DICT)
    mock_response.parsed = None
    mock_sdk_client.models.generate_content.return_value = mock_response

    client = GeminiClient(api_key="mock_key_123", model="gemini-2.5-flash", timeout=90.0)
    result = client.generate_structured(
        system_prompt="System instructions",
        user_prompt="Student profile details",
        response_schema=Roadmap,
    )

    assert isinstance(result, Roadmap)
    assert result.total_weeks == 12
    assert len(result.phases) == 1
    assert result.phases[0].steps[0].type == "learn"
    assert mock_sdk_client.models.generate_content.call_count == 1

    # Verify config options passed to generate_content
    call_args = mock_sdk_client.models.generate_content.call_args
    assert call_args.kwargs["model"] == "gemini-2.5-flash"
    assert call_args.kwargs["config"].max_output_tokens == 3000


@patch("builtins.print")
@patch("time.sleep", return_value=None)
@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_retries_429_with_extracted_delay_and_prints_metric(
    mock_get_sdk, mock_sleep, mock_print
):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    mock_success = MagicMock()
    mock_success.text = json.dumps(SAMPLE_ROADMAP_DICT)
    mock_success.parsed = None

    # First call fails with 429 containing metric and suggested retry delay
    error_msg = (
        "429 Quota exceeded for metric: 'generative-language.googleapis.com/generate_content_requests' "
        "and limit: 'GenerateContent requests per minute'. Please retry after 18.0s."
    )
    mock_sdk_client.models.generate_content.side_effect = [
        RuntimeError(error_msg),
        mock_success,
    ]

    client = GeminiClient(api_key="mock_key_123", model="gemini-2.5-flash")
    result = client.generate_structured(
        system_prompt="System instructions",
        user_prompt="Student profile details",
        response_schema=Roadmap,
    )

    assert isinstance(result, Roadmap)
    assert mock_sdk_client.models.generate_content.call_count == 2
    # Sleep called with extracted delay: 18.0s (capped at 60s)
    mock_sleep.assert_called_once_with(18.0)

    # Verify quota metric was printed to stdout
    print_output = " ".join(call[0][0] for call in mock_print.call_args_list if call[0])
    assert "generative-language.googleapis.com/generate_content_requests" in print_output
    assert "mock_key_123" not in print_output


@patch("time.sleep", return_value=None)
@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_retries_429_delay_capped_at_60(mock_get_sdk, mock_sleep):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    mock_success = MagicMock()
    mock_success.text = json.dumps(SAMPLE_ROADMAP_DICT)
    mock_success.parsed = None

    # First call fails with 429 suggesting 75s delay (must be capped at 60s)
    mock_sdk_client.models.generate_content.side_effect = [
        RuntimeError("429 Resource exhausted: Please retry after 75s."),
        mock_success,
    ]

    client = GeminiClient(api_key="mock_key_123", model="gemini-2.5-flash")
    result = client.generate_structured(
        system_prompt="System instructions",
        user_prompt="Student profile details",
        response_schema=Roadmap,
    )

    assert isinstance(result, Roadmap)
    assert mock_sdk_client.models.generate_content.call_count == 2
    mock_sleep.assert_called_once_with(60.0)


@patch("builtins.print")
@patch("time.sleep", return_value=None)
@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_retries_429_without_delay_defaults_to_60s_and_prints_metric(
    mock_get_sdk, mock_sleep, mock_print
):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    mock_success = MagicMock()
    mock_success.text = json.dumps(SAMPLE_ROADMAP_DICT)
    mock_success.parsed = None

    # First call fails with 429 with quota metric but no delay
    error_msg = "429 RESOURCE_EXHAUSTED: quota metric 'Generate Content API requests per minute'"
    mock_sdk_client.models.generate_content.side_effect = [
        RuntimeError(error_msg),
        mock_success,
    ]

    client = GeminiClient(api_key="mock_key_123", model="gemini-2.5-flash")
    result = client.generate_structured(
        system_prompt="System instructions",
        user_prompt="Student profile details",
        response_schema=Roadmap,
    )

    assert isinstance(result, Roadmap)
    assert mock_sdk_client.models.generate_content.call_count == 2
    mock_sleep.assert_called_once_with(60.0)

    print_output = " ".join(call[0][0] for call in mock_print.call_args_list if call[0])
    assert "Generate Content API requests per minute" in print_output


@patch("time.sleep", return_value=None)
@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_tries_fallback_model_on_503(mock_get_sdk, mock_sleep):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    mock_success = MagicMock()
    mock_success.text = json.dumps(SAMPLE_ROADMAP_DICT)
    mock_success.parsed = None

    # Main model fails 3 times with 503 high demand; fallback model succeeds
    mock_sdk_client.models.generate_content.side_effect = [
        RuntimeError("503 The model is overloaded due to high demand."),
        RuntimeError("503 Service unavailable."),
        RuntimeError("503 Overloaded."),
        mock_success,
    ]

    client = GeminiClient(
        api_key="mock_key_123",
        model="gemini-2.5-flash",
        fallback_model="gemini-1.5-flash",
    )
    result = client.generate_structured(
        system_prompt="System instructions",
        user_prompt="Student profile details",
        response_schema=Roadmap,
    )

    assert isinstance(result, Roadmap)
    assert mock_sdk_client.models.generate_content.call_count == 4
    fourth_call_model = mock_sdk_client.models.generate_content.call_args_list[3].kwargs["model"]
    assert fourth_call_model == "gemini-1.5-flash"


@patch("time.sleep", return_value=None)
@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_tries_fallback_model_on_504_deadline_exceeded(mock_get_sdk, mock_sleep):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    mock_success = MagicMock()
    mock_success.text = json.dumps(SAMPLE_ROADMAP_DICT)
    mock_success.parsed = None

    # Main model fails 3 times with 504 DEADLINE_EXCEEDED; fallback model succeeds
    mock_sdk_client.models.generate_content.side_effect = [
        RuntimeError("504 DEADLINE_EXCEEDED: request timed out"),
        RuntimeError("504 DEADLINE_EXCEEDED: request timed out"),
        RuntimeError("504 DEADLINE_EXCEEDED: request timed out"),
        mock_success,
    ]

    client = GeminiClient(
        api_key="mock_key_123",
        model="gemini-2.5-flash",
        fallback_model="gemini-1.5-flash",
    )
    result = client.generate_structured(
        system_prompt="System instructions",
        user_prompt="Student profile details",
        response_schema=Roadmap,
    )

    assert isinstance(result, Roadmap)
    assert mock_sdk_client.models.generate_content.call_count == 4
    fourth_call_model = mock_sdk_client.models.generate_content.call_args_list[3].kwargs["model"]
    assert fourth_call_model == "gemini-1.5-flash"


@patch("time.sleep", return_value=None)
@patch("app.ai.gemini_client.GeminiClient._get_sdk_client")
def test_gemini_client_fallback_model_also_fails(mock_get_sdk, mock_sleep):
    mock_sdk_client = MagicMock()
    mock_get_sdk.return_value = mock_sdk_client

    # All 4 calls fail (3 on main model + 1 on fallback model)
    mock_sdk_client.models.generate_content.side_effect = [
        RuntimeError("503 Service overloaded"),
        RuntimeError("503 Service overloaded"),
        RuntimeError("503 Service overloaded"),
        RuntimeError("503 Fallback also overloaded"),
    ]

    client = GeminiClient(
        api_key="mock_key_123",
        model="gemini-2.5-flash",
        fallback_model="gemini-1.5-flash",
    )
    with pytest.raises(AIValidationError) as exc_info:
        client.generate_structured(
            system_prompt="System instructions",
            user_prompt="Student profile details",
            response_schema=Roadmap,
        )

    assert "fallback model 'gemini-1.5-flash' failed" in str(exc_info.value)
    assert mock_sdk_client.models.generate_content.call_count == 4


def test_gemini_client_never_exposes_api_key_in_sanitization():
    secret_key = "AIzaSySecretTestingKey98765432101234"
    client = GeminiClient(api_key=secret_key, model="gemini-2.5-flash")

    leaked_msg = f"HTTP Error 403: Request failed with key {secret_key} on endpoint"
    sanitized = client._sanitize(leaked_msg)

    assert secret_key not in sanitized
    assert "[REDACTED_API_KEY]" in sanitized


def test_gemini_client_quota_metric_extraction():
    client = GeminiClient(api_key="dummy_key", model="gemini-2.5-flash")

    exc1 = RuntimeError("Quota exceeded for metric: 'generative-language.googleapis.com/requests'")
    assert client._extract_quota_metric(exc1) == "generative-language.googleapis.com/requests"

    exc2 = RuntimeError("Error: quota metric 'GenerateContent_RPM' exceeded")
    assert client._extract_quota_metric(exc2) == "GenerateContent_RPM"

    exc3 = RuntimeError("Generic 429 RESOURCE_EXHAUSTED without details")
    assert client._extract_quota_metric(exc3) == "RESOURCE_EXHAUSTED (Rate Limit / Quota Exceeded)"
