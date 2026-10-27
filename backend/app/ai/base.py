from abc import ABC, abstractmethod
from typing import Type, TypeVar
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class AIServiceError(Exception):
    """Base exception for AI provider and communication failures."""
    pass


class AIValidationError(AIServiceError):
    """Raised when the AI model fails to return output adhering to the requested Pydantic schema."""
    pass


class BaseAIClient(ABC):
    """Abstract interface for AI generation clients."""

    @abstractmethod
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Type[T],
    ) -> T:
        """Generates structured output validated against a Pydantic schema.

        Args:
            system_prompt: Guiding system instructions and guardrails.
            user_prompt: User request content and profile data.
            response_schema: Target Pydantic model class.

        Returns:
            An instance of response_schema populated with validated data.

        Raises:
            AIServiceError: If the provider call fails persistently.
            AIValidationError: If response parsing or schema validation fails.
        """
        pass
