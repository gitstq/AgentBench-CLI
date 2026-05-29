"""Test runner for AgentBench-CLI.

Executes individual test cases against an LLM provider and collects
results.
"""

import time
from typing import Any, Callable, Dict, List, Optional

from agentbench.llm.base import LLMProvider
from agentbench.scenarios.base import Scenario, ScenarioResult, TestCase
from agentbench.core.scorer import Scorer
from agentbench.utils.helpers import Timer, truncate


class TestRunner:
    """Run test cases against an LLM and collect scored results."""

    def __init__(
        self,
        provider: LLMProvider,
        scorer: Optional[Scorer] = None,
        verbose: bool = False,
    ) -> None:
        self.provider = provider
        self.scorer = scorer or Scorer()
        self.verbose = verbose

    def run_single(
        self,
        scenario: Scenario,
        test_case: Optional[TestCase] = None,
        timeout: float = 120.0,
    ) -> Dict[str, Any]:
        """Run a single test case and return a result dict.

        The returned dict contains:
        - scenario_name, scenario_difficulty
        - prompt, response
        - passed, score, grade
        - response_time
        - feedback
        - error (if any)
        """
        tc = test_case or scenario.get_random_test_case()
        prompt = scenario.generate_prompt(tc)

        result: Dict[str, Any] = {
            "scenario_name": scenario.name,
            "scenario_description": scenario.description,
            "scenario_difficulty": scenario.difficulty,
            "prompt": prompt,
            "response": "",
            "passed": False,
            "score": 0.0,
            "grade": "F",
            "response_time": 0.0,
            "feedback": "",
            "error": None,
        }

        # Build messages
        messages = [{"role": "user", "content": prompt}]

        # Call LLM with timing
        try:
            with Timer() as t:
                response = self.provider.chat(messages, temperature=0.3, max_tokens=2048)
            result["response"] = response
            result["response_time"] = round(t.elapsed, 3)
        except Exception as exc:
            result["error"] = str(exc)
            result["feedback"] = f"LLM call failed: {exc}"
            result["response_time"] = timeout
            return result

        # Validate response
        try:
            validation = scenario.validate_response(response, tc)
            result["passed"] = validation.passed
            result["feedback"] = validation.feedback

            # Compute composite score
            composite = self.scorer.composite_score(
                passed=validation.passed,
                accuracy_score=validation.score,
                response_time=result["response_time"],
            )
            result["score"] = composite
            result["grade"] = self.scorer.grade(composite)
        except Exception as exc:
            result["error"] = f"Validation error: {exc}"
            result["feedback"] = f"Validation failed: {exc}"

        if self.verbose:
            print(f"  [{result['grade']}] {scenario.name}: score={result['score']}, "
                  f"time={result['response_time']}s, passed={result['passed']}")

        return result

    def run_scenario(
        self,
        scenario: Scenario,
        num_cases: int = 1,
        timeout: float = 120.0,
    ) -> List[Dict[str, Any]]:
        """Run multiple test cases from a single scenario.

        If *num_cases* exceeds the available test cases, it wraps around.
        """
        cases = scenario.test_cases
        if not cases:
            return []

        results: List[Dict[str, Any]] = []
        for i in range(min(num_cases, len(cases))):
            tc = cases[i % len(cases)]
            result = self.run_single(scenario, tc, timeout)
            results.append(result)

        return results

    def run_all(
        self,
        scenarios: List[Scenario],
        cases_per_scenario: int = 1,
        timeout: float = 120.0,
        progress_callback: Optional[Callable[[int, int, Dict[str, Any]], None]] = None,
    ) -> List[Dict[str, Any]]:
        """Run test cases across all scenarios sequentially.

        *progress_callback* is called with (current_index, total, result_dict)
        after each test case completes.
        """
        all_results: List[Dict[str, Any]] = []
        total_tests = sum(min(cases_per_scenario, len(s.test_cases)) for s in scenarios)
        current = 0

        for scenario in scenarios:
            cases = scenario.test_cases
            for i in range(min(cases_per_scenario, len(cases))):
                tc = cases[i % len(cases)]
                result = self.run_single(scenario, tc, timeout)
                all_results.append(result)
                current += 1
                if progress_callback:
                    progress_callback(current, total_tests, result)

        return all_results
