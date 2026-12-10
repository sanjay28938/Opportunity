"""Loads all allowlisted agent tool modules so TOOL_REGISTRY is populated."""

from app.agents.tools import shared_tools  # noqa: F401
from app.agents.tools import student_tools  # noqa: F401
from app.agents.tools import college_tools  # noqa: F401
from app.agents.tools import head_admin_tools  # noqa: F401
from app.agents.tools.registry import (
    TOOL_REGISTRY,
    ToolExecutionError,
    ToolPermissionError,
    ToolSpec,
    describe_tools_for_role,
    execute_tool_guarded,
    get_tools_for_role,
)

__all__ = [
    "TOOL_REGISTRY",
    "ToolSpec",
    "ToolPermissionError",
    "ToolExecutionError",
    "describe_tools_for_role",
    "get_tools_for_role",
    "execute_tool_guarded",
]
