"""Abstract base class for LLM providers."""

import json
import urllib.request
import urllib.error
from abc import ABC, abstractmethod
from typing import Any, Dict, Generator, List, Optional


class LLMProvider(ABC):
    """Abstract base class that every LLM backend must implement.

    Subclasses need to override :meth:`chat` (and optionally
    :meth:`chat_stream`) to communicate with a specific API.
    """

    def __init__(
        self,
        model: str,
        api_key: str,
        api_base: Optional[str] = None,
        timeout: int = 120,
        max_retries: int = 3,
        **kwargs: Any,
    ) -> None:
        self.model = model
        self.api_key = api_key
        self.api_base = (api_base or "").rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.extra: Dict[str, Any] = kwargs

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    @abstractmethod
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> str:
        """Send *messages* to the model and return the assistant reply."""

    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs: Any,
    ) -> Generator[str, None, None]:
        """Yield incremental text chunks from the model.

        The default implementation falls back to :meth:`chat`.
        """
        yield self.chat(messages, temperature, max_tokens, **kwargs)

    # ------------------------------------------------------------------
    # HTTP helpers (shared by subclasses)
    # ------------------------------------------------------------------

    def _http_post(
        self,
        url: str,
        headers: Dict[str, str],
        body: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute an HTTP POST with retry logic and return parsed JSON."""
        last_err: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                data = json.dumps(body).encode("utf-8") if body else b""
                req = urllib.request.Request(url, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                last_err = exc
                error_body = ""
                try:
                    error_body = exc.read().decode("utf-8", errors="replace")
                except Exception:
                    pass
                if exc.code >= 500 and attempt < self.max_retries:
                    continue
                raise RuntimeError(
                    f"HTTP {exc.code} from {url}: {error_body}"
                ) from exc
            except (urllib.error.URLError, OSError, TimeoutError) as exc:
                last_err = exc
                if attempt < self.max_retries:
                    continue
                raise RuntimeError(f"Request to {url} failed after {self.max_retries} attempts: {exc}") from exc
        raise RuntimeError(f"Unexpected retry exhaustion: {last_err}")

    def _http_post_stream(
        self,
        url: str,
        headers: Dict[str, str],
        body: Optional[Dict[str, Any]] = None,
    ) -> Generator[Dict[str, Any], None, None]:
        """Execute a streaming HTTP POST and yield parsed SSE chunks."""
        data = json.dumps(body).encode("utf-8") if body else b""
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                buffer = ""
                for raw_chunk in iter(lambda: resp.read(1), b""):
                    buffer += raw_chunk.decode("utf-8", errors="replace")
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        line = line.strip()
                        if line.startswith("data: "):
                            payload = line[6:]
                            if payload == "[DONE]":
                                return
                            try:
                                yield json.loads(payload)
                            except json.JSONDecodeError:
                                continue
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            raise RuntimeError(f"Streaming request to {url} failed: {exc}") from exc

    # ------------------------------------------------------------------
    # Misc helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(model={self.model!r})"
