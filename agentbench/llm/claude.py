"""Anthropic Claude LLM provider.

Communicates with the Anthropic Messages API using only the Python
standard library.
"""

import json
from typing import Any, Dict, Generator, List, Optional

from agentbench.llm.base import LLMProvider


class ClaudeProvider(LLMProvider):
    """Provider for Anthropic Claude Messages API."""

    DEFAULT_BASE = "https://api.anthropic.com"
    API_VERSION = "2023-06-01"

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
            "x-api-key": self.api_key,
            "anthropic-version": self.API_VERSION,
        }

    @staticmethod
    def _convert_messages(
        messages: List[Dict[str, str]],
    ) -> tuple:
        """Convert OpenAI-style messages to Claude system/prompt format.

        Returns (system_str, list_of_content_dicts).
        """
        system_text = ""
        claude_messages: List[Dict[str, Any]] = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                system_text += content + "\n"
            elif role in ("user", "assistant"):
                claude_messages.append({"role": role, "content": content})

        system_text = system_text.strip()
        return system_text, claude_messages

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> str:
        """Send messages and return the assistant's reply text."""
        url = f"{self.api_base}/v1/messages"
        system_text, claude_messages = self._convert_messages(messages)

        body: Dict[str, Any] = {
            "model": self.model,
            "messages": claude_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if system_text:
            body["system"] = system_text
        body.update(self.extra)
        body.update(kwargs)

        data = self._http_post(url, self._build_headers(), body)

        try:
            return data["content"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected Claude response: {json.dumps(data)[:500]}") from exc

    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> Generator[str, None, None]:
        """Yield incremental text chunks from Claude."""
        url = f"{self.api_base}/v1/messages"
        system_text, claude_messages = self._convert_messages(messages)

        body: Dict[str, Any] = {
            "model": self.model,
            "messages": claude_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }
        if system_text:
            body["system"] = system_text
        body.update(self.extra)
        body.update(kwargs)

        for chunk in self._http_post_stream(url, self._build_headers(), body):
            event_type = chunk.get("type", "")
            if event_type == "content_block_delta":
                try:
                    text = chunk["delta"]["text"]
                    if text:
                        yield text
                except (KeyError, TypeError):
                    continue
