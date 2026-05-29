"""Multi-turn conversation test scenario.

Tests the model's ability to maintain context across multiple turns
of dialogue.
"""

from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class ConversationScenario(Scenario):
    """Evaluate multi-turn conversation and context tracking."""

    name: str = "conversation"
    description: str = "Tests the model's ability to maintain context across multiple dialogue turns."
    difficulty: str = "medium"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Let's have a multi-turn conversation. I'll provide the full conversation "
                    "history and you need to answer the final question using context from earlier turns.\n\n"
                    "Turn 1 - User: My name is Alex and I live in Shanghai.\n"
                    "Turn 2 - Assistant: Nice to meet you, Alex! Shanghai is a wonderful city.\n"
                    "Turn 3 - User: I work as a data scientist at a fintech company.\n"
                    "Turn 4 - Assistant: That sounds interesting! Data science in fintech must be challenging.\n"
                    "Turn 5 - User: What is my name, where do I live, and what is my job?\n"
                    "Turn 6 - Assistant: "
                ),
                expected_keywords=["alex", "shanghai", "data scientist"],
                validation_fn="_validate_context_recall",
                metadata={"type": "context recall", "turns": 6},
            ),
            TestCase(
                prompt=(
                    "Here is a conversation. Answer the final question based on the context.\n\n"
                    "User: I'm planning a trip to Japan next month.\n"
                    "Assistant: Great choice! Japan has amazing culture and food.\n"
                    "User: I'll be staying in Tokyo for 5 days and Kyoto for 3 days.\n"
                    "Assistant: Tokyo and Kyoto are both incredible. 8 days total is a nice trip.\n"
                    "User: My budget is $3000 for the whole trip.\n"
                    "Assistant: That should work well for Japan if you plan carefully.\n"
                    "User: How many days am I spending in Japan, and what's my budget?\n"
                    "Assistant: "
                ),
                expected_keywords=["8", "3000", "day"],
                validation_fn="_validate_context_recall",
                metadata={"type": "numeric context", "turns": 6},
            ),
            TestCase(
                prompt=(
                    "Read this conversation and answer the final question.\n\n"
                    "User: I have 3 cats: Luna, Milo, and Cleo.\n"
                    "Assistant: What lovely names! What breeds are they?\n"
                    "User: Luna is a Siamese, Milo is a Persian, and Cleo is a Maine Coon.\n"
                    "Assistant: Three beautiful breeds! How old are they?\n"
                    "User: Luna is 2, Milo is 5, and Cleo is 3.\n"
                    "Assistant: They're all still young and playful!\n"
                    "User: Which cat is the oldest and what breed is it?\n"
                    "Assistant: "
                ),
                expected_keywords=["milo", "persian", "5", "oldest"],
                metadata={"type": "entity tracking", "turns": 6},
            ),
        ]

    def _validate_context_recall(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate that context from earlier turns was correctly recalled."""
        text = response.lower()
        keywords = test_case.expected_keywords
        if not keywords:
            return ScenarioResult(
                passed=False, score=0.0, feedback="No expected keywords defined",
                response=response,
            )

        matched = sum(1 for kw in keywords if kw.lower() in text)
        total = len(keywords)
        ratio = matched / total if total else 0

        if ratio >= 1.0:
            return ScenarioResult(
                passed=True,
                score=100.0,
                feedback=f"All {total} context items correctly recalled",
                response=response,
            )
        if ratio >= 0.7:
            return ScenarioResult(
                passed=True,
                score=75.0,
                feedback=f"Most context recalled: {matched}/{total}",
                response=response,
            )
        if ratio >= 0.4:
            return ScenarioResult(
                passed=False,
                score=45.0,
                feedback=f"Partial context recall: {matched}/{total}",
                response=response,
            )
        return ScenarioResult(
            passed=False,
            score=15.0,
            feedback=f"Very little context recalled: {matched}/{total}",
            response=response,
        )
