"""OpenAI-compatible LLM provider.

Supports the standard OpenAI Chat Completions API, including compatible
backends such as vLLM, Ollama, LiteLLM, and any other OpenAI-compatible
server.
"""

import json
from typing import Any, Dict, Generator, List, Optional

from agentbench.llm.base import LLMProvider


class OpenAIProvider(LLMProvider):
    """Provider for OpenAI-compatible chat completion APIs."""

    DEFAULT_BASE = "https://api.openai.com/v1"

    def __init__(
        self,
        model: str,
        api_key: str,
        api_base: Optional[str] = None,
        timeout: int = 120,
        max_retries: int = 3,
        **kwargs: Any,
    ) -> None:
        super().__init__(model, api_key, api_base, timeout, max_retries, **kwargs)
        self.api_base = self.api_base or self.DEFAULT_BASE

    def _build_headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> str:
        """Send messages and return the assistant's reply text."""
        url = f"{self.api_base}/chat/completions"
        body: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        body.update(self.extra)
        body.update(kwargs)

        data = self._http_post(url, self._build_headers(), body)

        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected response format: {json.dumps(data)[:500]}") from exc

    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> Generator[str, None, None]:
        """Yield incremental text chunks from the model."""
        url = f"{self.api_base}/chat/completions"
        body: Dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        body.update(self.extra)
        body.update(kwargs)

        for chunk in self._http_post_stream(url, self._build_headers(), body):
            try:
                delta = chunk["choices"][0].get("delta", {})
                content = delta.get("content", "")
                if content:
                    yield content
            except (KeyError, IndexError, TypeError):
                continue
