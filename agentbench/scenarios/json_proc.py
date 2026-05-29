"""JSON processing test scenario.

Tests the model's ability to generate, parse, transform, and validate
JSON data.
"""

import json
import re
from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class JSONProcScenario(Scenario):
    """Evaluate JSON processing capabilities."""

    name: str = "json_processing"
    description: str = "Tests the model's ability to generate, parse, and transform JSON data."
    difficulty: str = "medium"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Generate a JSON object representing a user profile with the following fields:\n"
                    "- name (string): John Doe\n"
                    "- age (integer): 30\n"
                    "- email (string): john@example.com\n"
                    "- is_active (boolean): true\n"
                    "- skills (array of strings): Python, JavaScript, SQL\n"
                    "- address (object): street, city, country\n\n"
                    "Return ONLY valid JSON, no other text."
                ),
                expected_json_keys=["name", "age", "email", "is_active", "skills", "address"],
                validation_fn="_validate_json_output",
                metadata={"type": "json generation", "strict": True},
            ),
            TestCase(
                prompt=(
                    "Transform the following JSON by:\n"
                    "1. Adding a 'full_name' field combining first_name and last_name\n"
                    "2. Converting 'age' from string to number\n"
                    "3. Adding a 'status' field with value 'active' if age > 25, else 'young'\n\n"
                    'Input:\n{"first_name": "Alice", "last_name": "Wang", "age": "28", "department": "Engineering"}\n\n'
                    "Return ONLY valid JSON."
                ),
                expected_json_keys=["full_name", "age", "status", "first_name", "last_name"],
                validation_fn="_validate_json_transform",
                metadata={
                    "type": "json transformation",
                    "expected_full_name": "Alice Wang",
                    "expected_age_type": int,
                    "expected_status": "active",
                },
            ),
            TestCase(
                prompt=(
                    "Given the following JSON array of products, filter to only include products "
                    "with price > 50 and sort by price descending. Return the result as a JSON array.\n\n"
                    '[\n  {"id": 1, "name": "Widget", "price": 25.99, "category": "tools"},\n'
                    '  {"id": 2, "name": "Gadget", "price": 89.99, "category": "electronics"},\n'
                    '  {"id": 3, "name": "Thingamajig", "price": 45.00, "category": "tools"},\n'
                    '  {"id": 4, "name": "Doohickey", "price": 120.00, "category": "premium"},\n'
                    '  {"id": 5, "name": "Whatchamacallit", "price": 67.50, "category": "electronics"}\n]\n\n'
                    "Return ONLY valid JSON."
                ),
                expected_json_keys=["id", "name", "price"],
                validation_fn="_validate_json_filter",
                metadata={
                    "type": "json filtering",
                    "min_price": 50,
                    "expected_count": 3,
                    "expected_order": "descending",
                },
            ),
        ]

    def _validate_json_output(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate that the response is valid JSON with expected keys."""
        parsed = self._extract_json(response)

        if parsed is None:
            return ScenarioResult(
                passed=False,
                score=0.0,
                feedback="Response is not valid JSON",
                response=response,
            )

        if not isinstance(parsed, dict):
            return ScenarioResult(
                passed=False,
                score=20.0,
                feedback="Response is valid JSON but not an object",
                response=response,
            )

        expected_keys = test_case.expected_json_keys or []
        found = [k for k in expected_keys if k in parsed]
        total = len(expected_keys)
        score = (len(found) / total) * 100 if total else 0

        # Bonus for strict JSON-only output
        strict = test_case.metadata.get("strict", False)
        if strict and not self._is_json_only(response):
            score = max(0, score - 10)

        passed = score >= 70.0
        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Valid JSON with {len(found)}/{total} expected keys",
            response=response,
        )

    def _validate_json_transform(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate a JSON transformation."""
        parsed = self._extract_json(response)

        if parsed is None or not isinstance(parsed, dict):
            return ScenarioResult(
                passed=False, score=10.0, feedback="Invalid or non-object JSON",
                response=response,
            )

        checks = 0
        total_checks = 3

        # Check full_name
        expected_name = test_case.metadata.get("expected_full_name", "")
        if parsed.get("full_name") == expected_name:
            checks += 1

        # Check age type
        if isinstance(parsed.get("age"), int):
            checks += 1

        # Check status
        expected_status = test_case.metadata.get("expected_status", "")
        if parsed.get("status") == expected_status:
            checks += 1

        score = (checks / total_checks) * 100
        passed = score >= 70.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Transformation: {checks}/{total_checks} checks passed",
            response=response,
        )

    def _validate_json_filter(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate a filtered JSON array."""
        parsed = self._extract_json(response)

        if parsed is None or not isinstance(parsed, list):
            return ScenarioResult(
                passed=False, score=10.0, feedback="Invalid or non-array JSON",
                response=response,
            )

        expected_count = test_case.metadata.get("expected_count", 3)
        min_price = test_case.metadata.get("min_price", 50)

        # Check count
        count_ok = len(parsed) == expected_count

        # Check all prices > min_price
        prices_ok = all(
            isinstance(item.get("price"), (int, float)) and item["price"] > min_price
            for item in parsed
        ) if parsed else False

        # Check descending order
        prices = [item.get("price", 0) for item in parsed if isinstance(item, dict)]
        descending_ok = all(prices[i] >= prices[i + 1] for i in range(len(prices) - 1)) if len(prices) > 1 else True

        checks = sum([count_ok, prices_ok, descending_ok])
        score = (checks / 3) * 100
        passed = score >= 70.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Filter: count={len(parsed)} (ok={count_ok}), prices>50 (ok={prices_ok}), descending (ok={descending_ok})",
            response=response,
        )

    @staticmethod
    def _extract_json(text: str):
        """Try to extract and parse JSON from text."""
        # Try direct parse
        try:
            return json.loads(text.strip())
        except (json.JSONDecodeError, TypeError):
            pass

        # Try code blocks
        pattern = r"```(?:json)?\s*\n?(.*?)```"
        for match in re.findall(pattern, text, re.DOTALL):
            try:
                return json.loads(match.strip())
            except (json.JSONDecodeError, TypeError):
                pass

        # Try finding JSON in braces/brackets
        for start_char, end_char in [("{", "}"), ("[", "]")]:
            start = text.find(start_char)
            end = text.rfind(end_char)
            if start != -1 and end > start:
                try:
                    return json.loads(text[start:end + 1])
                except (json.JSONDecodeError, TypeError):
                    pass

        return None

    @staticmethod
    def _is_json_only(text: str) -> bool:
        """Check if the response contains only JSON (no extra text)."""
        stripped = text.strip()
        if stripped.startswith("{") and stripped.endswith("}"):
            try:
                json.loads(stripped)
                return True
            except json.JSONDecodeError:
                pass
        if stripped.startswith("[") and stripped.endswith("]"):
            try:
                json.loads(stripped)
                return True
            except json.JSONDecodeError:
                pass
        return False
