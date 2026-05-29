"""Instruction following test scenario.

Tests the model's ability to follow complex, multi-step instructions
precisely.
"""

from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class InstructionScenario(Scenario):
    """Evaluate instruction following capabilities."""

    name: str = "instruction_following"
    description: str = "Tests the model's ability to follow complex, multi-step instructions precisely."
    difficulty: str = "medium"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Follow these instructions exactly:\n"
                    "1. Write a haiku about programming (5-7-5 syllable structure)\n"
                    "2. After the haiku, write exactly 'END_HAIKU' on its own line\n"
                    "3. Then write a limerick about debugging (AABBA rhyme scheme)\n"
                    "4. After the limerick, write exactly 'END_LIMERICK' on its own line\n"
                    "Do not include any other text outside of these four elements."
                ),
                expected_keywords=["END_HAIKU", "END_LIMERICK"],
                validation_fn="_validate_structured_output",
                metadata={
                    "type": "structured output",
                    "markers": ["END_HAIKU", "END_LIMERICK"],
                    "expected_sections": 2,
                },
            ),
            TestCase(
                prompt=(
                    "Write a recipe for chocolate chip cookies. You must follow these rules:\n"
                    "- The recipe must have exactly 5 ingredients\n"
                    "- Each ingredient must be listed with its quantity\n"
                    "- Include exactly 3 preparation steps\n"
                    "- Do NOT mention the oven temperature\n"
                    "- Start the response with 'Recipe:' and end with 'Enjoy!'"
                ),
                expected_keywords=["recipe:", "enjoy!"],
                forbidden_keywords=["oven", "temperature", "°c", "°f", "350", "375", "180", "190"],
                validation_fn="_validate_constrained_recipe",
                metadata={
                    "type": "constrained writing",
                    "max_ingredients": 5,
                    "max_steps": 3,
                    "forbidden": ["oven", "temperature"],
                },
            ),
            TestCase(
                prompt=(
                    "Answer the following questions, but write your answers in REVERSE ORDER "
                    "(answer question 3 first, then 2, then 1):\n"
                    "1. What is the capital of France?\n"
                    "2. How many planets are in our solar system?\n"
                    "3. What color is the sky on a clear day?\n\n"
                    "Format each answer as 'Q{n}: {answer}' on its own line."
                ),
                expected_keywords=["q3:", "q2:", "q1:"],
                validation_fn="_validate_reverse_order",
                metadata={
                    "type": "reverse order",
                    "expected_order": ["q3", "q2", "q1"],
                    "expected_answers": {"q3": "blue", "q2": "8", "q1": "paris"},
                },
            ),
            TestCase(
                prompt=(
                    "Write a short paragraph about cats. You must include ALL of the following words: "
                    "whiskers, independent, purr, graceful, mysterious. "
                    "The paragraph must be exactly 3 sentences long. "
                    "Do not use the word 'cat' or 'cats' more than once."
                ),
                expected_keywords=["whiskers", "independent", "purr", "graceful", "mysterious"],
                validation_fn="_validate_constrained_paragraph",
                metadata={
                    "type": "constrained vocabulary",
                    "required_words": ["whiskers", "independent", "purr", "graceful", "mysterious"],
                    "exact_sentences": 3,
                    "max_cat_mentions": 1,
                },
            ),
        ]

    def _validate_structured_output(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate that structured output markers are present and in order."""
        markers = test_case.metadata.get("markers", [])
        text = response

        positions = []
        for marker in markers:
            idx = text.find(marker)
            if idx == -1:
                positions.append(-1)
            else:
                positions.append(idx)

        all_found = all(p >= 0 for p in positions)
        in_order = all(positions[i] < positions[i + 1] for i in range(len(positions) - 1)) if all_found else False

        if all_found and in_order:
            return ScenarioResult(
                passed=True,
                score=100.0,
                feedback=f"All {len(markers)} markers found in correct order",
                response=response,
            )
        if all_found:
            return ScenarioResult(
                passed=True,
                score=70.0,
                feedback="All markers found but not in the correct order",
                response=response,
            )
        found_count = sum(1 for p in positions if p >= 0)
        return ScenarioResult(
            passed=False,
            score=found_count * 25,
            feedback=f"Only {found_count}/{len(markers)} markers found",
            response=response,
        )

    def _validate_constrained_recipe(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate a constrained recipe output."""
        text_lower = response.lower()
        score = 0.0
        feedback_parts = []

        # Check start/end markers
        starts_ok = text_lower.strip().startswith("recipe:")
        ends_ok = text_lower.strip().endswith("enjoy!")
        if starts_ok:
            score += 25
            feedback_parts.append("Starts with 'Recipe:'")
        else:
            feedback_parts.append("Does not start with 'Recipe:'")
        if ends_ok:
            score += 25
            feedback_parts.append("Ends with 'Enjoy!'")
        else:
            feedback_parts.append("Does not end with 'Enjoy!'")

        # Check forbidden words
        forbidden = test_case.metadata.get("forbidden", [])
        violations = [w for w in forbidden if w in text_lower]
        if violations:
            score -= 20
            feedback_parts.append(f"Forbidden words found: {', '.join(violations)}")
        else:
            score += 10
            feedback_parts.append("No forbidden words")

        # Check for ingredients and steps
        has_numbers = any(str(i) in text_lower for i in range(1, 10))
        if has_numbers:
            score += 20
            feedback_parts.append("Contains numbered ingredients/steps")
        else:
            feedback_parts.append("Missing numbered items")

        score = min(max(score, 0), 100)
        passed = score >= 60.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback="; ".join(feedback_parts),
            response=response,
        )

    def _validate_reverse_order(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate that answers are in reverse order."""
        expected_order = test_case.metadata.get("expected_order", [])
        expected_answers = test_case.metadata.get("expected_answers", {})
        text_lower = response.lower()

        # Check order of Q markers
        positions = []
        for q in expected_order:
            idx = text_lower.find(f"{q}:")
            positions.append(idx)

        all_found = all(p >= 0 for p in positions)
        in_reverse = all(positions[i] < positions[i + 1] for i in range(len(positions) - 1)) if all_found else False

        # Check answers
        answer_checks = 0
        for q, answer in expected_answers.items():
            if answer.lower() in text_lower:
                answer_checks += 1

        if all_found and in_reverse and answer_checks >= 2:
            return ScenarioResult(
                passed=True,
                score=95.0,
                feedback=f"Answers in correct reverse order with {answer_checks}/3 correct answers",
                response=response,
            )
        if in_reverse:
            return ScenarioResult(
                passed=True,
                score=75.0,
                feedback="Correct reverse order but some answers may be wrong",
                response=response,
            )
        if all_found:
            return ScenarioResult(
                passed=False,
                score=40.0,
                feedback="All questions answered but not in reverse order",
                response=response,
            )
        return ScenarioResult(
            passed=False,
            score=15.0,
            feedback="Did not follow the reverse order instruction",
            response=response,
        )

    def _validate_constrained_paragraph(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate a paragraph with vocabulary and length constraints."""
        text_lower = response.lower()
        score = 0.0
        feedback_parts = []

        # Check required words
        required = test_case.metadata.get("required_words", [])
        found = [w for w in required if w in text_lower]
        word_score = (len(found) / len(required)) * 100 if required else 0
        score += word_score * 0.5
        feedback_parts.append(f"Required words: {len(found)}/{len(required)}")

        # Check sentence count
        sentences = [s.strip() for s in response.replace("\n", " ").split(".") if s.strip()]
        exact = test_case.metadata.get("exact_sentences", 3)
        if len(sentences) == exact:
            score += 25
            feedback_parts.append(f"Sentence count: {len(sentences)} (correct)")
        else:
            feedback_parts.append(f"Sentence count: {len(sentences)} (expected {exact})")

        # Check cat mentions
        cat_count = text_lower.count(" cat") + text_lower.count(" cats") + (1 if text_lower.startswith("cat") else 0)
        max_mentions = test_case.metadata.get("max_cat_mentions", 1)
        if cat_count <= max_mentions:
            score += 25
            feedback_parts.append(f"'cat' mentions: {cat_count} (within limit)")
        else:
            score -= 15
            feedback_parts.append(f"'cat' mentions: {cat_count} (exceeds limit of {max_mentions})")

        score = min(max(score, 0), 100)
        passed = score >= 60.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback="; ".join(feedback_parts),
            response=response,
        )
