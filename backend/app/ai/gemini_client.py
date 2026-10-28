import json
import logging
import re
import time
from typing import Type, TypeVar
from pydantic import BaseModel, ValidationError

from app.ai.base import BaseAIClient, AIServiceError, AIValidationError
from app.config import settings

logger = logging.getLogger("opportunity.ai.gemini")

T = TypeVar("T", bound=BaseModel)


class GeminiClient(BaseAIClient):
    """Google Gemini implementation of BaseAIClient supporting configurable models,

    request timeouts, max output token limits, smart 429/503/504 retries, quota metric reporting,
    fallback model invocation, and strict Pydantic validation.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        fallback_model: str | None = None,
        timeout: float | None = None,
        max_output_tokens: int = 3000,
    ):
        self.api_key = api_key if api_key is not None else settings.GEMINI_API_KEY
        self.model = model if model is not None else settings.GEMINI_MODEL
        self.fallback_model = (
            fallback_model if fallback_model is not None else settings.GEMINI_FALLBACK_MODEL
        )
        self.timeout = timeout if timeout is not None else settings.GEMINI_TIMEOUT_SECONDS
        self.max_output_tokens = max_output_tokens
        self.last_latency: float | None = None
        self.last_token_usage: dict[str, int | None] = {
            "prompt_tokens": None,
            "candidate_tokens": None,
            "total_tokens": None,
        }

    def _sanitize(self, message: str) -> str:
        """Removes API keys or potential credential tokens from error messages and logs."""
        if not message:
            return ""
        sanitized = message
        if self.api_key:
            sanitized = sanitized.replace(self.api_key, "[REDACTED_API_KEY]")
        # Regex catch for standard Google API keys (AIzaSy...)
        sanitized = re.sub(r"AIzaSy[A-Za-z0-9_-]{33}", "[REDACTED_API_KEY]", sanitized)
        return sanitized

    def _clean_error_message(self, exc: Exception) -> str:
        """Extracts a concise, single-line error description without bloated payloads."""
        raw = str(exc).strip()
        first_line = raw.split("\n")[0]
        sanitized = self._sanitize(first_line)
        if len(sanitized) > 140:
            sanitized = sanitized[:137] + "..."
        return sanitized

    def _extract_quota_metric(self, exc: Exception) -> str:
        """Extracts the quota metric name or limit description from a 429 error, sanitized of any credentials."""
        msg = str(exc)

        # 1. Quota exceeded for metric: '...'
        match = re.search(r"Quota exceeded for metric:\s*['\"]([^'\"]+)['\"]", msg, re.IGNORECASE)
        if match:
            return self._sanitize(match.group(1))

        # 2. quota metric '...'
        match = re.search(r"quota metric\s*['\"]([^'\"]+)['\"]", msg, re.IGNORECASE)
        if match:
            return self._sanitize(match.group(1))

        # 3. limit: '...'
        match = re.search(r"limit:\s*['\"]([^'\"]+)['\"]", msg, re.IGNORECASE)
        if match:
            return self._sanitize(match.group(1))

        # 4. QuotaFailure violations description
        match = re.search(
            r"['\"]?description['\"]?:\s*['\"]([^'\"]*quota[^'\"]*)['\"]", msg, re.IGNORECASE
        )
        if match:
            return self._sanitize(match.group(1))

        # 5. Generic quota descriptor fallback
        if "RESOURCE_EXHAUSTED" in msg:
            return "RESOURCE_EXHAUSTED (Rate Limit / Quota Exceeded)"
        return "Rate Limit / Quota Exceeded (429)"

    def _is_503_or_504(self, exc: Exception) -> bool:
        """Checks if exception corresponds to high demand, service overload, or deadline timeout."""
        msg = str(exc)
        return (
            "503" in msg
            or "504" in msg
            or "UNAVAILABLE" in msg
            or "DEADLINE_EXCEEDED" in msg
            or "deadline exceeded" in msg.lower()
            or "overloaded" in msg.lower()
            or "high demand" in msg.lower()
            or "timed out" in msg.lower()
        )

    def _calculate_retry_delay(self, exc: Exception, attempt: int) -> float:
        """Calculates backoff delay based on error type:

        - 429 / Quota: Reads retry delay from error (capped at 60s); otherwise waits 60s.
                       Prints the quota metric name (never API key).
        - 503 / 504: Exponential backoff (5s, then 15s).
        - Other (JSON/network): 2s, then 4s.
        """
        msg = str(exc)

        # 1. Check for 429 Rate Limit / Quota Exceeded
        is_429 = (
            "429" in msg
            or "RESOURCE_EXHAUSTED" in msg
            or "quota" in msg.lower()
            or "rate limit" in msg.lower()
        )
        if is_429:
            quota_metric = self._extract_quota_metric(exc)
            delay_match = re.search(
                r"(?:retry\s+(?:after|in)|retryDelay[\"':\s]+)\s*([0-9]+(?:\.[0-9]+)?)\s*s?",
                msg,
                re.IGNORECASE,
            )
            if delay_match:
                try:
                    suggested = float(delay_match.group(1))
                    delay = min(max(suggested, 1.0), 60.0)
                    print(
                        f"\n[QUOTA ALERT] 429 Rate Limit hit for metric: '{quota_metric}'. "
                        f"Waiting suggested {delay:.1f}s before attempt {attempt + 2}..."
                    )
                    return delay
                except ValueError:
                    pass

            print(
                f"\n[QUOTA ALERT] 429 Rate Limit hit for metric: '{quota_metric}'. "
                f"No delay specified. Waiting 60.0s before attempt {attempt + 2}..."
            )
            return 60.0

        # 2. Check for 503/504 Service Unavailable / Deadline Exceeded / High Demand
        if self._is_503_or_504(exc):
            return 5.0 if attempt == 0 else 15.0

        # 3. Standard transient failure
        return 2.0 if attempt == 0 else 4.0

    def _get_sdk_client(self):
        """Initializes and returns the google-genai client."""
        if not self.api_key or not self.api_key.strip():
            raise AIServiceError(
                "GEMINI_API_KEY is not configured. Please set GEMINI_API_KEY in your .env file."
            )
        try:
            from google import genai
            from google.genai import types

            http_options = types.HttpOptions(
                timeout=float(self.timeout * 1000) if self.timeout else None
            )
            return genai.Client(api_key=self.api_key, http_options=http_options)
        except ImportError as e:
            raise AIServiceError(
                "The 'google-genai' library is required. Install it using 'pip install google-genai'."
            ) from e

    def _execute_single_call(
        self,
        model_name: str,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
    ) -> T:
        """Executes a single generate_content API call and validates against response_schema."""
        client = self._get_sdk_client()
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=response_schema,
            max_output_tokens=self.max_output_tokens,
            temperature=0.2,
        )

        start_time = time.perf_counter()
        response = client.models.generate_content(
            model=model_name,
            contents=user_prompt,
            config=config,
        )
        call_latency = round(time.perf_counter() - start_time, 3)

        usage = getattr(response, "usage_metadata", None)
        prompt_tokens = getattr(usage, "prompt_token_count", None) if usage is not None else None
        candidates_tokens = getattr(usage, "candidates_token_count", None) if usage is not None else None
        total_tokens = getattr(usage, "total_token_count", None) if usage is not None else None

        if hasattr(prompt_tokens, "_mock_return_value"):
            prompt_tokens = None
        if hasattr(candidates_tokens, "_mock_return_value"):
            candidates_tokens = None
        if hasattr(total_tokens, "_mock_return_value"):
            total_tokens = None

        self.last_latency = call_latency
        self.last_token_usage = {
            "prompt_tokens": prompt_tokens,
            "candidate_tokens": candidates_tokens,
            "total_tokens": total_tokens,
        }

        logger.info(
            "Gemini AI call completed in %.2fs (model=%s, prompt_tokens=%s, candidate_tokens=%s, total_tokens=%s)",
            call_latency,
            model_name,
            prompt_tokens,
            candidates_tokens,
            total_tokens,
        )

        if hasattr(response, "parsed") and isinstance(response.parsed, response_schema):
            return response.parsed

        raw_text = getattr(response, "text", "") or ""
        if not raw_text.strip():
            raise AIValidationError(f"Gemini model '{model_name}' returned an empty response.")

        return response_schema.model_validate_json(raw_text)

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
    ) -> T:
        """Invokes Gemini with structured JSON output, retrying up to 3 attempts,

        and falling back to GEMINI_FALLBACK_MODEL on 503/504 errors if configured.
        """
        max_attempts = 3
        last_exception: Exception | None = None

        # 1. Try with main model up to max_attempts
        for attempt in range(max_attempts):
            try:
                return self._execute_single_call(
                    self.model, system_prompt, user_prompt, response_schema
                )
            except Exception as exc:
                last_exception = exc
                clean_err = self._clean_error_message(exc)
                exc_type = type(exc).__name__

                if attempt < max_attempts - 1:
                    delay = self._calculate_retry_delay(exc, attempt)
                    logger.warning(
                        "Gemini attempt %d/%d on '%s' failed (%s: %s). Waiting %.1fs...",
                        attempt + 1,
                        max_attempts,
                        self.model,
                        exc_type,
                        clean_err,
                        delay,
                    )
                    time.sleep(delay)
                    continue

                logger.error(
                    "Gemini attempt %d/%d on '%s' failed permanently (%s: %s).",
                    attempt + 1,
                    max_attempts,
                    self.model,
                    exc_type,
                    clean_err,
                )

        # 2. Check if eligible for fallback model (503/504 and fallback model configured)
        if (
            last_exception
            and self._is_503_or_504(last_exception)
            and self.fallback_model
            and self.fallback_model.strip()
            and self.fallback_model != self.model
        ):
            clean_main_err = self._clean_error_message(last_exception)
            logger.warning(
                "Main model '%s' failed with service/deadline error (%s). Trying fallback model '%s' once...",
                self.model,
                clean_main_err,
                self.fallback_model,
            )
            try:
                return self._execute_single_call(
                    self.fallback_model, system_prompt, user_prompt, response_schema
                )
            except Exception as fallback_exc:
                clean_fallback_err = self._clean_error_message(fallback_exc)
                logger.error(
                    "Fallback model '%s' also failed (%s).",
                    self.fallback_model,
                    clean_fallback_err,
                )
                raise AIValidationError(
                    f"Main model '{self.model}' failed after {max_attempts} attempts, and fallback model '{self.fallback_model}' failed: {clean_fallback_err}"
                ) from fallback_exc

        # 3. Final failure
        clean_final_err = (
            self._clean_error_message(last_exception) if last_exception else "Unknown error"
        )
        raise AIValidationError(
            f"Failed to generate valid structured data with model '{self.model}' after {max_attempts} attempts: {clean_final_err}"
        ) from last_exception
