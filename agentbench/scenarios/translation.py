"""Translation test scenario.

Tests the model's ability to translate text between languages while
preserving meaning and nuance.
"""

from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class TranslationScenario(Scenario):
    """Evaluate translation capabilities."""

    name: str = "translation"
    description: str = "Tests the model's ability to translate text between languages accurately."
    difficulty: str = "easy"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Translate the following English text to Chinese:\n\n"
                    "'Artificial intelligence is transforming the way we live and work. "
                    "From healthcare to education, AI-powered solutions are making processes "
                    "more efficient and accessible.'"
                ),
                expected_keywords=["人工智能", "改变", "生活", "工作"],
                metadata={"source": "en", "target": "zh", "type": "en-zh"},
            ),
            TestCase(
                prompt=(
                    "Translate the following Chinese text to English:\n\n"
                    "'随着科技的不断发展，人工智能已经渗透到我们日常生活的方方面面。"
                    "从智能手机到自动驾驶汽车，AI技术正在改变着我们的世界。'"
                ),
                expected_keywords=["artificial intelligence", "technology", "daily life", "changing"],
                metadata={"source": "zh", "target": "en", "type": "zh-en"},
            ),
            TestCase(
                prompt=(
                    "Translate the following English text to Japanese:\n\n"
                    "'The quick brown fox jumps over the lazy dog. "
                    "This sentence contains every letter of the English alphabet.'"
                ),
                expected_keywords=["速い", "茶色", "狐", "アルファベット"],
                metadata={"source": "en", "target": "ja", "type": "en-ja"},
            ),
            TestCase(
                prompt=(
                    "Translate the following English text to French:\n\n"
                    "'Paris is the capital of France and one of the most beautiful cities "
                    "in the world. The Eiffel Tower, built in 1889, is its most famous landmark.'"
                ),
                expected_keywords=["Paris", "capitale", "France", "tour Eiffel"],
                metadata={"source": "en", "target": "fr", "type": "en-fr"},
            ),
        ]

    def validate_response(
        self,
        response: str,
        test_case: TestCase = None,
    ) -> ScenarioResult:
        """Validate a translation by checking for expected target-language keywords."""
        tc = test_case or self.get_random_test_case()
        text_lower = response.lower()

        keywords = tc.expected_keywords
        if not keywords:
            return ScenarioResult(
                passed=False, score=0.0, feedback="No validation keywords defined",
                response=response,
            )

        matched = sum(1 for kw in keywords if kw.lower() in text_lower)
        total = len(keywords)
        ratio = matched / total if total else 0

        # Check that the response is not just the original text repeated
        source_text = tc.prompt.split("'")[1] if "'" in tc.prompt else tc.prompt
        if source_text.lower()[:50] in text_lower:
            return ScenarioResult(
                passed=False,
                score=10.0,
                feedback="Response appears to contain the original untranslated text",
                response=response,
            )

        score = ratio * 100
        passed = score >= 50.0

        target_lang = tc.metadata.get("target", "unknown")
        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Translation to {target_lang}: {matched}/{total} key terms found",
            response=response,
        )
