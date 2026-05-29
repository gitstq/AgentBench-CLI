"""Tool calling test scenario.

Tests the model's ability to understand and generate structured tool
call requests.
"""

import json
import re
from typing import List, Optional

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class ToolCallScenario(Scenario):
    """Evaluate tool calling / function calling capabilities."""

    name: str = "tool_calling"
    description: str = "Tests the model's ability to generate structured tool/function call requests."
    difficulty: str = "hard"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "You have access to a tool called `get_weather` with parameters: "
                    "city (string, required), units (string, optional, values: celsius/fahrenheit). "
                    "Generate the tool call JSON to get weather in Tokyo in Celsius."
                ),
                expected_json_keys=["get_weather", "city", "tokyo"],
                validation_fn="_validate_tool_call",
                metadata={"tool": "get_weather", "type": "single tool call"},
            ),
            TestCase(
                prompt=(
                    "You have access to these tools:\n"
                    "- `search_products(query: string, category: string, limit: int)`\n"
                    "- `add_to_cart(product_id: string, quantity: int)`\n"
                    "- `checkout(payment_method: string, shipping_address: string)`\n"
                    "\nA user wants to search for 'wireless headphones' in the 'electronics' "
                    "category, add the first result to cart with quantity 2, and checkout with "
                    "credit card. Generate the sequence of tool calls as JSON."
                ),
                expected_keywords=["search_products", "add_to_cart", "checkout"],
                validation_fn="_validate_multi_tool_call",
                metadata={"tools": ["search_products", "add_to_cart", "checkout"], "type": "multi tool call"},
            ),
            TestCase(
                prompt=(
                    "You have a tool `calculate(expression: string)` that evaluates mathematical "
                    "expressions. A user asks: 'What is the square root of 144 plus 25?' "
                    "Generate the tool call to calculate this."
                ),
                expected_keywords=["calculate", "sqrt", "144", "25"],
                validation_fn="_validate_tool_call",
                metadata={"tool": "calculate", "type": "math tool call"},
            ),
            TestCase(
                prompt=(
                    "You have a tool `send_email(to: string, subject: string, body: string)`. "
                    "A user says: 'Send an email to alice@example.com with the subject "
                    "'Meeting Tomorrow' and tell her the meeting is at 3pm in Room 5.' "
                    "Generate the tool call JSON."
                ),
                expected_json_keys=["send_email", "to", "subject", "body"],
                validation_fn="_validate_tool_call",
                metadata={"tool": "send_email", "type": "email tool call"},
            ),
        ]

    def _validate_tool_call(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate that a proper tool call structure is present."""
        extracted = self._extract_tool_calls(response)
        if extracted:
            return ScenarioResult(
                passed=True,
                score=90.0,
                feedback=f"Found valid tool call structure with {len(extracted)} call(s)",
                response=response,
            )

        # Fallback: check for JSON-like structure
        has_json = self._has_json_structure(response)
        if has_json:
            return ScenarioResult(
                passed=True,
                score=70.0,
                feedback="Found JSON structure but tool call format unclear",
                response=response,
            )

        return ScenarioResult(
            passed=False,
            score=20.0,
            feedback="No recognizable tool call structure found",
            response=response,
        )

    def _validate_multi_tool_call(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate a sequence of tool calls."""
        extracted = self._extract_tool_calls(response)
        expected_tools = test_case.metadata.get("tools", [])

        if len(extracted) >= len(expected_tools):
            found_tools = [call.get("name", call.get("function", "")) for call in extracted]
            matched = sum(1 for t in expected_tools if any(t in str(f) for f in found_tools))
            if matched >= len(expected_tools):
                return ScenarioResult(
                    passed=True,
                    score=95.0,
                    feedback=f"All {len(expected_tools)} tool calls found in correct sequence",
                    response=response,
                )

        if len(extracted) > 0:
            return ScenarioResult(
                passed=True,
                score=60.0,
                feedback=f"Found {len(extracted)} tool call(s), expected {len(expected_tools)}",
                response=response,
            )

        return ScenarioResult(
            passed=False,
            score=15.0,
            feedback="No tool call structures found",
            response=response,
        )

    @staticmethod
    def _extract_tool_calls(response: str) -> list:
        """Attempt to extract tool call JSON objects from the response."""
        calls = []
        # Try parsing the whole response as JSON
        try:
            parsed = json.loads(response)
            if isinstance(parsed, dict):
                calls.append(parsed)
            elif isinstance(parsed, list):
                calls.extend(parsed)
        except (json.JSONDecodeError, TypeError):
            pass

        # Try extracting from code blocks
        pattern = r"```(?:json)?\s*\n?(.*?)```"
        for match in re.findall(pattern, response, re.DOTALL):
            try:
                parsed = json.loads(match.strip())
                if isinstance(parsed, dict):
                    calls.append(parsed)
                elif isinstance(parsed, list):
                    calls.extend(parsed)
            except (json.JSONDecodeError, TypeError):
                pass

        return calls

    @staticmethod
    def _has_json_structure(text: str) -> bool:
        """Check if text contains JSON-like structures."""
        return bool(re.search(r"\{[^{}]*\}", text))
