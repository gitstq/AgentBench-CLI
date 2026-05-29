"""Utility helpers for AgentBench-CLI."""

import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


def timestamp() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).isoformat()


def ensure_dir(path: str) -> None:
    """Ensure a directory exists, creating it if necessary."""
    os.makedirs(path, exist_ok=True)


def safe_json_loads(text: str, default: Optional[Any] = None) -> Any:
    """Safely parse a JSON string, returning *default* on failure."""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError, ValueError):
        return default if default is not None else {}


def truncate(text: str, max_len: int = 200, suffix: str = "...") -> str:
    """Truncate *text* to *max_len* characters, appending *suffix* if needed."""
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def extract_code_blocks(text: str) -> List[str]:
    """Extract fenced code blocks from markdown text."""
    pattern = r"```(?:\w*)\n?(.*?)```"
    return re.findall(pattern, text, re.DOTALL)


def extract_json_from_response(text: str) -> Optional[Dict[str, Any]]:
    """Attempt to extract a JSON object from an LLM response."""
    # Try direct parse first
    try:
        result = json.loads(text)
        if isinstance(result, dict):
            return result
    except (json.JSONDecodeError, TypeError, ValueError):
        pass

    # Try extracting from code blocks
    for block in extract_code_blocks(text):
        try:
            result = json.loads(block.strip())
            if isinstance(result, dict):
                return result
        except (json.JSONDecodeError, TypeError, ValueError):
            continue

    # Try finding JSON-like structures with braces (non-greedy)
    brace_match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if brace_match:
        try:
            result = json.loads(brace_match.group())
            if isinstance(result, dict):
                return result
        except (json.JSONDecodeError, TypeError, ValueError):
            pass

    return None


def match_keywords(text: str, keywords: List[str], case_sensitive: bool = False) -> Tuple[int, int]:
    """Count how many *keywords* appear in *text*.

    Returns (matched_count, total_count).
    """
    if not keywords:
        return 0, 0
    target = text if case_sensitive else text.lower()
    matched = sum(
        1 for kw in keywords if (kw if case_sensitive else kw.lower()) in target
    )
    return matched, len(keywords)


def regex_match(text: str, pattern: str) -> bool:
    """Return True if *pattern* matches anywhere in *text*."""
    try:
        return bool(re.search(pattern, text))
    except re.error:
        return False


def format_duration(seconds: float) -> str:
    """Format a duration in seconds to a human-readable string."""
    if seconds < 1.0:
        return f"{seconds * 1000:.0f}ms"
    if seconds < 60.0:
        return f"{seconds:.2f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes}m {secs:.1f}s"


def grade_from_score(score: float) -> str:
    """Convert a 0-100 score to a letter grade."""
    if score >= 95:
        return "S"
    if score >= 85:
        return "A"
    if score >= 70:
        return "B"
    if score >= 55:
        return "C"
    if score >= 40:
        return "D"
    return "F"


def color_text(text: str, color: str) -> str:
    """Wrap *text* with ANSI escape codes for the given *color*.

    Supported colors: red, green, yellow, blue, magenta, cyan, white, bold, reset.
    """
    codes = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "bold": "\033[1m",
        "reset": "\033[0m",
    }
    code = codes.get(color, "")
    reset = codes["reset"]
    return f"{code}{text}{reset}"


def progress_bar(current: int, total: int, width: int = 40, fill_char: str = "=") -> str:
    """Generate a text-based progress bar."""
    if total <= 0:
        return "[" + fill_char * width + "] 100%"
    ratio = min(current / total, 1.0)
    filled = int(width * ratio)
    bar = fill_char * filled + " " * (width - filled)
    pct = ratio * 100
    return f"[{bar}] {pct:.0f}%"


class Timer:
    """A simple context-manager timer."""

    def __init__(self) -> None:
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.elapsed: float = 0.0

    def __enter__(self) -> "Timer":
        self.start_time = time.monotonic()
        return self

    def __exit__(self, *args: Any) -> None:
        self.end_time = time.monotonic()
        self.elapsed = self.end_time - self.start_time


def is_stdout_tty() -> bool:
    """Check whether stdout is a TTY (for color output decisions)."""
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()
