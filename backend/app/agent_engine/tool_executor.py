from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

ToolHandler = Callable[[dict[str, Any]], Any]


@dataclass(frozen=True)
class ToolResult:
    tool_name: str
    ok: bool
    output: Any = None
    error: str | None = None


class ToolExecutor:
    """Explicit allowlist-based tool executor. Never uses eval() or exec()."""

    def __init__(self) -> None:
        self._registry: dict[str, ToolHandler] = {}

    def register(self, name: str, handler: ToolHandler) -> None:
        cleaned = (name or "").strip()
        if not cleaned or not callable(handler):
            raise ValueError("Tool name must be non-empty and handler must be callable.")
        self._registry[cleaned] = handler

    def registered_tools(self) -> list[str]:
        return sorted(self._registry.keys())

    def execute(self, name: str, payload: dict[str, Any] | None = None) -> ToolResult:
        cleaned = (name or "").strip()
        if cleaned not in self._registry:
            return ToolResult(
                tool_name=cleaned or "<empty>",
                ok=False,
                error=f"Tool '{cleaned}' is not registered.",
            )
        try:
            result = self._registry[cleaned](payload or {})
            return ToolResult(tool_name=cleaned, ok=True, output=result)
        except Exception as exc:
            return ToolResult(tool_name=cleaned, ok=False, error=str(exc))