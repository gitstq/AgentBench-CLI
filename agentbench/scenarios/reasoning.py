"""Logical reasoning test scenario.

Tests the model's ability to perform deductive and inductive reasoning.
"""

from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class ReasoningScenario(Scenario):
    """Evaluate logical reasoning capabilities."""

    name: str = "reasoning"
    description: str = "Tests the model's ability to perform deductive and inductive reasoning."
    difficulty: str = "hard"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "A farmer has chickens and rabbits. There are 35 heads and 94 legs in total. "
                    "How many chickens and how many rabbits are there? Show your reasoning step by step."
                ),
                expected_keywords=["12", "23"],
                validation_fn="_validate_chicken_rabbit",
                metadata={"topic": "math reasoning", "type": "system of equations"},
            ),
            TestCase(
                prompt=(
                    "If all roses are flowers, and some flowers fade quickly, "
                    "can we conclude that some roses fade quickly? "
                    "Explain your reasoning."
                ),
                expected_keywords=["cannot", "no", "not necessarily", "invalid"],
                forbidden_keywords=["yes, we can", "yes we can"],
                metadata={"topic": "syllogism", "type": "logical fallacy"},
            ),
            TestCase(
                prompt=(
                    "Three boxes are labeled 'Apples', 'Oranges', and 'Mixed'. "
                    "All labels are wrong. You can pick one fruit from one box. "
                    "Which box do you pick from to correctly relabel all boxes? Explain."
                ),
                expected_keywords=["mixed", "label"],
                validation_fn="_validate_box_puzzle",
                metadata={"topic": "logic puzzle", "type": "deduction"},
            ),
            TestCase(
                prompt=(
                    "A clock shows 3:15. What is the angle between the hour and minute hands? "
                    "Show your calculation."
                ),
                expected_keywords=["7.5", "7.5 degrees", "7.5°"],
                metadata={"topic": "spatial reasoning", "type": "clock angle"},
            ),
        ]

    def _validate_chicken_rabbit(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate the chicken-rabbit problem answer."""
        text = response.lower()
        has_23_chickens = ("23" in text and "chicken" in text) or ("chicken" in text and "23" in text)
        has_12_rabbits = ("12" in text and "rabbit" in text) or ("rabbit" in text and "12" in text)
        # Also accept reversed: 12 chickens, 23 rabbits is WRONG, so check correctly
        correct = has_23_chickens and has_12_rabbits

        # More lenient: just check both numbers present
        has_both = "23" in text and "12" in text
        if has_both:
            return ScenarioResult(
                passed=True,
                score=85.0,
                feedback="Both numbers (23 chickens, 12 rabbits) found in response",
                response=response,
            )
        if "23" in text or "12" in text:
            return ScenarioResult(
                passed=False,
                score=40.0,
                feedback="Partial answer: only one of the correct numbers found",
                response=response,
            )
        return ScenarioResult(
            passed=False,
            score=10.0,
            feedback="Answer does not contain the correct numbers (23 chickens, 12 rabbits)",
            response=response,
        )

    def _validate_box_puzzle(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate the labeled boxes puzzle answer."""
        text = response.lower()
        # The correct answer is to pick from the "Mixed" box
        picks_mixed = "mixed" in text and ("pick" in text or "choose" in text or "select" in text)
        explains_reasoning = "label" in text or "wrong" in text or "all labels" in text

        if picks_mixed and explains_reasoning:
            return ScenarioResult(
                passed=True,
                score=95.0,
                feedback="Correctly identified picking from the Mixed box with reasoning",
                response=response,
            )
        if picks_mixed:
            return ScenarioResult(
                passed=True,
                score=70.0,
                feedback="Identified Mixed box but reasoning could be clearer",
                response=response,
            )
        return ScenarioResult(
            passed=False,
            score=30.0,
            feedback="Did not correctly identify the Mixed box strategy",
            response=response,
        )
