"""Base classes for test scenarios."""

import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TestCase:
    """A single test case within a scenario."""

    prompt: str
    expected_keywords: List[str] = field(default_factory=list)
    expected_regex: Optional[str] = None
    expected_json_keys: Optional[List[str]] = None
    forbidden_keywords: List[str] = field(default_factory=list)
    validation_fn: Optional[str] = None  # name of a custom validation method
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScenarioResult:
    """Result of evaluating a single test case."""

    passed: bool
    score: float  # 0.0 - 100.0
    feedback: str
    response: str = ""
    response_time: float = 0.0
    test_case_index: int = 0
    error: Optional[str] = None

    def __post_init__(self) -> None:
        self.score = float(self.score)
        self.response_time = float(self.response_time)


class Scenario(ABC):
    """Abstract base class for all test scenarios.

    Every scenario must define:
    - ``name``: a short identifier
    - ``description``: a human-readable explanation
    - ``difficulty``: one of "easy", "medium", "hard"
    - ``test_cases``: a list of :class:`TestCase` objects (at least 3)
    """

    name: str = "base"
    description: str = "Base scenario"
    difficulty: str = "medium"

    def __init__(self) -> None:
        self._test_cases: Optional[List[TestCase]] = None

    @property
    @abstractmethod
    def test_cases(self) -> List[TestCase]:
        """Return the list of test cases for this scenario."""

    def get_random_test_case(self) -> TestCase:
        """Return a random test case from the scenario."""
        cases = self.test_cases
        if not cases:
            raise ValueError(f"Scenario '{self.name}' has no test cases")
        return random.choice(cases)

    def generate_prompt(self, test_case: Optional[TestCase] = None) -> str:
        """Return the prompt for a given test case (or a random one)."""
        tc = test_case or self.get_random_test_case()
        return tc.prompt

    def validate_response(
        self,
        response: str,
        test_case: Optional[TestCase] = None,
    ) -> ScenarioResult:
        """Validate an LLM response against a test case.

        The default implementation checks keywords, regex, JSON keys,
        and forbidden keywords.  Subclasses may override for custom logic.
        """
        tc = test_case or self.get_random_test_case()
        score = 0.0
        feedback_parts: List[str] = []

        # --- Keyword matching ---
        if tc.expected_keywords:
            text_lower = response.lower()
            matched = sum(
                1 for kw in tc.expected_keywords if kw.lower() in text_lower
            )
            total = len(tc.expected_keywords)
            kw_score = (matched / total) * 100 if total else 0.0
            feedback_parts.append(f"Keywords: {matched}/{total} matched")
            score += kw_score
        else:
            kw_score = 0

        # --- Regex matching ---
        if tc.expected_regex:
            import re
            if re.search(tc.expected_regex, response):
                score += 30
                feedback_parts.append("Regex: matched")
            else:
                feedback_parts.append("Regex: not matched")

        # --- JSON key validation ---
        if tc.expected_json_keys:
            import json
            try:
                parsed = json.loads(response)
                if isinstance(parsed, dict):
                    found = sum(1 for k in tc.expected_json_keys if k in parsed)
                    total = len(tc.expected_json_keys)
                    json_score = (found / total) * 100 if total else 0
                    score += json_score
                    feedback_parts.append(f"JSON keys: {found}/{total} found")
                else:
                    feedback_parts.append("JSON: response is not a dict")
            except (json.JSONDecodeError, TypeError):
                feedback_parts.append("JSON: failed to parse")

        # --- Forbidden keywords ---
        if tc.forbidden_keywords:
            text_lower = response.lower()
            violations = [
                kw for kw in tc.forbidden_keywords if kw.lower() in text_lower
            ]
            if violations:
                score = max(0, score - len(violations) * 20)
                feedback_parts.append(f"Forbidden keywords found: {', '.join(violations)}")

        # --- Custom validation ---
        if tc.validation_fn:
            custom_result = self._run_custom_validation(tc.validation_fn, response, tc)
            if custom_result is not None:
                score = custom_result.score
                feedback_parts.append(custom_result.feedback)
                return ScenarioResult(
                    passed=custom_result.passed,
                    score=score,
                    feedback="; ".join(feedback_parts),
                    response=response,
                )

        # Normalize score to 0-100
        score = min(max(score, 0.0), 100.0)
        passed = score >= 60.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback="; ".join(feedback_parts) if feedback_parts else "No validation criteria",
            response=response,
        )

    def _run_custom_validation(
        self,
        method_name: str,
        response: str,
        test_case: TestCase,
    ) -> Optional[ScenarioResult]:
        """Run a custom validation method by name."""
        method = getattr(self, method_name, None)
        if callable(method):
            return method(response, test_case)
        return None

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r}, difficulty={self.difficulty!r})"
