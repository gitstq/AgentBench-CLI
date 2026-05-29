"""Scoring system for AgentBench-CLI.

Provides accuracy scoring, response time scoring, composite scoring,
and letter grade assignment.
"""

from typing import Any, Dict

from agentbench.utils.helpers import grade_from_score


class Scorer:
    """Evaluate and score test results.

    The scoring system considers:
    - Accuracy: keyword matching, regex matching, JSON validation
    - Response time: faster responses get bonus points
    - Composite: weighted combination of accuracy and time
    """

    # Time thresholds (in seconds) for response time scoring
    FAST_THRESHOLD: float = 5.0
    MEDIUM_THRESHOLD: float = 15.0
    SLOW_THRESHOLD: float = 30.0

    # Weights for composite scoring
    ACCURACY_WEIGHT: float = 0.85
    TIME_WEIGHT: float = 0.15

    def score_accuracy(
        self,
        passed: bool,
        accuracy_score: float,
    ) -> float:
        """Return a normalized accuracy score (0-100).

        If the test case passed, the accuracy_score is used directly.
        If it failed, the score is halved to reflect partial credit.
        """
        if passed:
            return min(max(accuracy_score, 0.0), 100.0)
        return min(max(accuracy_score * 0.5, 0.0), 100.0)

    def score_response_time(self, response_time: float) -> float:
        """Score the response time (0-100).

        - Under FAST_THRESHOLD: 100 points
        - Under MEDIUM_THRESHOLD: 80 points
        - Under SLOW_THRESHOLD: 50 points
        - Above SLOW_THRESHOLD: linearly decreasing, minimum 10
        """
        if response_time <= self.FAST_THRESHOLD:
            return 100.0
        if response_time <= self.MEDIUM_THRESHOLD:
            # Linear interpolation between 100 and 80
            ratio = (response_time - self.FAST_THRESHOLD) / (self.MEDIUM_THRESHOLD - self.FAST_THRESHOLD)
            return 100.0 - ratio * 20.0
        if response_time <= self.SLOW_THRESHOLD:
            # Linear interpolation between 80 and 50
            ratio = (response_time - self.MEDIUM_THRESHOLD) / (self.SLOW_THRESHOLD - self.MEDIUM_THRESHOLD)
            return 80.0 - ratio * 30.0
        # Beyond slow threshold: 50 -> 10 over the next 30 seconds
        extra = response_time - self.SLOW_THRESHOLD
        return max(10.0, 50.0 - extra * 1.33)

    def composite_score(
        self,
        passed: bool,
        accuracy_score: float,
        response_time: float,
    ) -> float:
        """Calculate a weighted composite score.

        Combines accuracy and response time scores using the configured
        weights.
        """
        acc = self.score_accuracy(passed, accuracy_score)
        time_score = self.score_response_time(response_time)
        composite = acc * self.ACCURACY_WEIGHT + time_score * self.TIME_WEIGHT
        return round(min(max(composite, 0.0), 100.0), 2)

    def grade(self, score: float) -> str:
        """Convert a numeric score to a letter grade (S/A/B/C/D/F)."""
        return grade_from_score(score)

    def summarize_results(self, results: list) -> Dict[str, Any]:
        """Generate summary statistics from a list of result dicts.

        Each result dict should have keys: ``passed``, ``score``,
        ``response_time``, ``scenario_name``.
        """
        if not results:
            return {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "pass_rate": 0.0,
                "avg_score": 0.0,
                "avg_response_time": 0.0,
                "grade": "F",
                "by_scenario": {},
            }

        total = len(results)
        passed = sum(1 for r in results if r.get("passed", False))
        failed = total - passed
        scores = [r.get("score", 0.0) for r in results]
        times = [r.get("response_time", 0.0) for r in results]

        avg_score = sum(scores) / total
        avg_time = sum(times) / total if times else 0.0

        # Per-scenario breakdown
        by_scenario: Dict[str, Dict[str, Any]] = {}
        for r in results:
            name = r.get("scenario_name", "unknown")
            if name not in by_scenario:
                by_scenario[name] = {
                    "total": 0,
                    "passed": 0,
                    "scores": [],
                    "times": [],
                }
            by_scenario[name]["total"] += 1
            if r.get("passed", False):
                by_scenario[name]["passed"] += 1
            by_scenario[name]["scores"].append(r.get("score", 0.0))
            by_scenario[name]["times"].append(r.get("response_time", 0.0))

        # Compute per-scenario averages
        for name, data in by_scenario.items():
            s = data["scores"]
            t = data["times"]
            data["avg_score"] = round(sum(s) / len(s), 2) if s else 0.0
            data["avg_time"] = round(sum(t) / len(t), 2) if t else 0.0
            data["grade"] = self.grade(data["avg_score"])
            # Remove raw lists from summary
            del data["scores"]
            del data["times"]

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": round(passed / total * 100, 1) if total else 0.0,
            "avg_score": round(avg_score, 2),
            "avg_response_time": round(avg_time, 2),
            "grade": self.grade(avg_score),
            "by_scenario": by_scenario,
        }
