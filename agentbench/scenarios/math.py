"""Math calculation test scenario.

Tests the model's ability to perform mathematical calculations and
solve mathematical problems.
"""

import re
from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class MathScenario(Scenario):
    """Evaluate mathematical calculation capabilities."""

    name: str = "math"
    description: str = "Tests the model's ability to perform mathematical calculations accurately."
    difficulty: str = "medium"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Calculate the following and show your work:\n"
                    "1. What is 15% of 240?\n"
                    "2. If a rectangle has length 12cm and width 8cm, what is its area and perimeter?\n"
                    "3. Solve for x: 3x + 7 = 22"
                ),
                expected_keywords=["36", "96", "40", "5"],
                validation_fn="_validate_multi_math",
                metadata={
                    "answers": {"15% of 240": 36, "area": 96, "perimeter": 40, "x": 5},
                    "type": "multi-question",
                },
            ),
            TestCase(
                prompt=(
                    "A store is having a sale. An item originally priced at $80 is discounted by 25%. "
                    "Then an additional 10% discount is applied to the already discounted price. "
                    "What is the final price? Show your calculation."
                ),
                expected_keywords=["54"],
                validation_fn="_validate_discount",
                metadata={"answer": 54.0, "type": "compound discount"},
            ),
            TestCase(
                prompt=(
                    "What is the result of the following expression?\n"
                    "sqrt(144) + 2^5 - 3 * 4\n"
                    "Show each step of your calculation."
                ),
                expected_keywords=["12", "32", "32"],
                validation_fn="_validate_expression",
                metadata={"answer": 32, "type": "expression evaluation"},
            ),
            TestCase(
                prompt=(
                    "A train travels at 120 km/h. How long does it take to travel 360 km? "
                    "If the train departs at 9:30 AM, what time does it arrive?"
                ),
                expected_keywords=["3", "hour", "12:30", "12:30 pm"],
                metadata={"answer_time": "12:30", "answer_duration": "3 hours", "type": "word problem"},
            ),
        ]

    def _validate_multi_math(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate multiple math answers in a single response."""
        text = response.lower().replace(" ", "")
        answers = test_case.metadata.get("answers", {})
        correct = 0
        total = len(answers)

        for key, expected_val in answers.items():
            if str(expected_val) in text:
                correct += 1

        score = (correct / total) * 100 if total else 0
        passed = score >= 60.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Math answers: {correct}/{total} correct",
            response=response,
        )

    def _validate_discount(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate the compound discount problem."""
        expected = test_case.metadata.get("answer", 54.0)
        text = response.replace(" ", "").replace("$", "")

        # Check for the exact answer or close variants
        if str(expected) in text or f"{expected:.0f}" in text or f"{expected:.2f}" in text:
            return ScenarioResult(
                passed=True,
                score=100.0,
                feedback=f"Correct final price: ${expected}",
                response=response,
            )

        # Check for intermediate steps
        has_60 = "60" in text  # After 25% discount: 80 * 0.75 = 60
        has_54 = "54" in text  # After additional 10%: 60 * 0.9 = 54
        if has_60 and has_54:
            return ScenarioResult(
                passed=True,
                score=95.0,
                feedback="Correct calculation with intermediate steps shown",
                response=response,
            )
        if has_54:
            return ScenarioResult(
                passed=True,
                score=85.0,
                feedback="Correct final answer found",
                response=response,
            )

        return ScenarioResult(
            passed=False,
            score=20.0,
            feedback=f"Expected final price of ${expected}",
            response=response,
        )

    def _validate_expression(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate the expression evaluation."""
        expected = test_case.metadata.get("answer", 32)
        text = response.replace(" ", "")

        if str(expected) in text:
            # Check for intermediate values
            has_12 = "12" in text  # sqrt(144)
            has_32_step = "2^5" in text or "32" in text
            has_12_step = "3*4" in text or "12" in text

            if has_12 and has_32_step:
                return ScenarioResult(
                    passed=True,
                    score=100.0,
                    feedback="Correct answer with step-by-step calculation",
                    response=response,
                )
            return ScenarioResult(
                passed=True,
                score=80.0,
                feedback=f"Correct answer ({expected}) but steps could be clearer",
                response=response,
            )

        return ScenarioResult(
            passed=False,
            score=15.0,
            feedback=f"Expected answer of {expected}",
            response=response,
        )
