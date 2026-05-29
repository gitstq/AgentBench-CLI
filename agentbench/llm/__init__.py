"""LLM provider modules for AgentBench-CLI."""

from agentbench.llm.base import LLMProvider
from agentbench.llm.openai import OpenAIProvider
from agentbench.llm.claude import ClaudeProvider
from agentbench.llm.glm import GLMProvider

PROVIDERS: dict = {
    "openai": OpenAIProvider,
    "claude": ClaudeProvider,
    "glm": GLMProvider,
}


def get_provider(name: str) -> type:
    """Return the provider class for the given *name*.

    Raises ``ValueError`` if the name is unknown.
    """
    name_lower = name.lower()
    if name_lower not in PROVIDERS:
        available = ", ".join(sorted(PROVIDERS.keys()))
        raise ValueError(f"Unknown provider '{name}'. Available: {available}")
    return PROVIDERS[name_lower]


__all__ = [
    "LLMProvider",
    "OpenAIProvider",
    "ClaudeProvider",
    "GLMProvider",
    "PROVIDERS",
    "get_provider",
]
