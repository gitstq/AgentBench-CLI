"""Text summarization test scenario.

Tests the model's ability to produce concise, accurate summaries of
longer text passages.
"""

from typing import List

from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase


class SummaryScenario(Scenario):
    """Evaluate text summarization capabilities."""

    name: str = "summarization"
    description: str = "Tests the model's ability to produce concise, accurate summaries."
    difficulty: str = "medium"

    @property
    def test_cases(self) -> List[TestCase]:
        return [
            TestCase(
                prompt=(
                    "Summarize the following text in 2-3 sentences:\n\n"
                    "Artificial intelligence has undergone remarkable transformations since its inception "
                    "in the mid-20th century. Early AI research focused on symbolic reasoning and "
                    "rule-based systems, which achieved limited success in narrow domains. The advent "
                    "of machine learning in the 1980s and 1990s brought a paradigm shift, enabling "
                    "systems to learn from data rather than relying solely on hand-crafted rules. "
                    "Deep learning, powered by neural networks with many layers, emerged in the 2010s "
                    "as the dominant approach, achieving breakthroughs in image recognition, natural "
                    "language processing, and game playing. Today, large language models represent "
                    "the cutting edge, demonstrating remarkable abilities in text generation, "
                    "reasoning, and multi-modal understanding. Despite these advances, challenges "
                    "remain in areas such as AI safety, bias mitigation, and the development of "
                    "systems that can truly understand and reason about the world."
                ),
                expected_keywords=["artificial intelligence", "machine learning", "deep learning"],
                validation_fn="_validate_summary_length",
                metadata={"type": "technical summary", "max_sentences": 3},
            ),
            TestCase(
                prompt=(
                    "Provide a one-paragraph summary of this news article:\n\n"
                    "The European Space Agency's Juice spacecraft successfully launched from "
                    "French Guiana on April 14, 2023, aboard an Ariane 5 rocket. The mission, "
                    "which stands for Jupiter Icy Moons Explorer, is expected to reach Jupiter "
                    "in July 2031 after a series of gravity-assist flybys. Juice will study "
                    "three of Jupiter's largest moons - Ganymede, Callisto, and Europa - which "
                    "are thought to harbor subsurface oceans beneath their icy crusts. Scientists "
                    "believe these oceans could potentially support microbial life. The spacecraft "
                    "carries 10 state-of-the-art scientific instruments and will spend over three "
                    "years studying the Jovian system. This mission represents Europe's first "
                    "dedicated Jupiter exploration effort and could provide crucial insights into "
                    "the potential for life beyond Earth."
                ),
                expected_keywords=["juice", "jupiter", "moons", "ocean"],
                metadata={"type": "news summary", "max_paragraphs": 1},
            ),
            TestCase(
                prompt=(
                    "Summarize the key points of this product review in bullet points (3-5 bullets):\n\n"
                    "I've been using the TechPro X1 laptop for the past three months and it has been "
                    "a mixed experience. On the positive side, the battery life is exceptional - I "
                    "regularly get 12+ hours on a single charge, which is perfect for my work travel. "
                    "The display is bright and sharp with excellent color accuracy, making it great "
                    "for photo editing. The keyboard is comfortable for extended typing sessions. "
                    "However, the fan noise is noticeably loud under moderate load, and the trackpad "
                    "can be inconsistent - sometimes failing to register taps. The included 16GB RAM "
                    "is adequate but not upgradable, which is disappointing at this price point. "
                    "The build quality feels premium with its aluminum chassis, though it's slightly "
                    "heavier than competitors. Overall, it's a good laptop with some notable flaws "
                    "that keep it from being great."
                ),
                expected_keywords=["battery", "display", "fan", "trackpad", "ram"],
                validation_fn="_validate_bullet_summary",
                metadata={"type": "review summary", "format": "bullets"},
            ),
        ]

    def _validate_summary_length(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate that the summary is appropriately concise."""
        # Count sentences
        sentences = [s.strip() for s in response.replace("\n", " ").split(".") if s.strip()]
        max_sentences = test_case.metadata.get("max_sentences", 5)

        # Check keyword presence
        text_lower = response.lower()
        keywords = test_case.expected_keywords
        matched = sum(1 for kw in keywords if kw.lower() in text_lower)
        total = len(keywords) if keywords else 1
        keyword_score = (matched / total) * 100

        if len(sentences) <= max_sentences:
            length_penalty = 0
            length_feedback = f"Length OK ({len(sentences)} sentences)"
        else:
            excess = len(sentences) - max_sentences
            length_penalty = min(excess * 10, 30)
            length_feedback = f"Too long ({len(sentences)} sentences, max {max_sentences})"

        score = max(0, keyword_score - length_penalty)
        passed = score >= 60.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Keywords: {matched}/{total}; {length_feedback}",
            response=response,
        )

    def _validate_bullet_summary(
        self, response: str, test_case: TestCase
    ) -> ScenarioResult:
        """Validate a bullet-point summary."""
        has_bullets = "-" in response or "*" in response or "•" in response

        text_lower = response.lower()
        keywords = test_case.expected_keywords
        matched = sum(1 for kw in keywords if kw.lower() in text_lower)
        total = len(keywords) if keywords else 1
        keyword_score = (matched / total) * 100

        if not has_bullets:
            keyword_score -= 15

        score = max(0, keyword_score)
        passed = score >= 60.0

        return ScenarioResult(
            passed=passed,
            score=score,
            feedback=f"Keywords: {matched}/{total}; Bullet format: {'yes' if has_bullets else 'no'}",
            response=response,
        )
