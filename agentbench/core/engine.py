"""Core benchmark engine for AgentBench-CLI.

Orchestrates test execution with concurrency, timeout control, retry
logic, and progress reporting.
"""

import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError
from typing import Any, Callable, Dict, List, Optional

from agentbench.llm.base import LLMProvider
from agentbench.scenarios.base import Scenario, TestCase
from agentbench.core.runner import TestRunner
from agentbench.core.scorer import Scorer
from agentbench.utils.helpers import Timer, timestamp, format_duration


class BenchmarkEngine:
    """Main benchmark engine that orchestrates test execution.

    Features:
    - Concurrent test execution via thread pool
    - Per-test timeout control
    - Retry on failure
    - Progress callbacks
    - Result aggregation and summary
    """

    def __init__(
        self,
        provider: LLMProvider,
        scorer: Optional[Scorer] = None,
        max_workers: int = 4,
        timeout: float = 120.0,
        max_retries: int = 2,
        verbose: bool = False,
    ) -> None:
        self.provider = provider
        self.scorer = scorer or Scorer()
        self.max_workers = max_workers
        self.timeout = timeout
        self.max_retries = max_retries
        self.verbose = verbose
        self.runner = TestRunner(provider, self.scorer, verbose)

    def run(
        self,
        scenarios: List[Scenario],
        cases_per_scenario: int = 1,
        progress_callback: Optional[Callable[[int, int, Dict[str, Any]], None]] = None,
    ) -> Dict[str, Any]:
        """Execute all tests and return a comprehensive result report.

        Parameters
        ----------
        scenarios:
            List of :class:`Scenario` instances to test.
        cases_per_scenario:
            How many test cases to run per scenario.
        progress_callback:
            Optional callback invoked as ``(current, total, result)`` after
            each test completes.

        Returns
        -------
        dict
            A report dict with keys: ``metadata``, ``results``, ``summary``.
        """
        start_time = time.monotonic()

        # Build the flat list of (scenario, test_case) pairs
        work_items: List[tuple] = []
        for scenario in scenarios:
            cases = scenario.test_cases
            for i in range(min(cases_per_scenario, len(cases))):
                work_items.append((scenario, cases[i % len(cases)]))

        total = len(work_items)
        results: List[Dict[str, Any]] = []
        completed = 0

        if self.verbose:
            print(f"\n{'='*60}")
            print(f"  AgentBench - Starting {total} test(s) with {self.max_workers} worker(s)")
            print(f"  Model: {self.provider.model}")
            print(f"  Timeout: {self.timeout}s per test")
            print(f"{'='*60}\n")

        # Execute tests concurrently
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_item = {}
            for scenario, tc in work_items:
                future = executor.submit(
                    self._run_with_retry, scenario, tc
                )
                future_to_item[future] = (scenario, tc)

            for future in as_completed(future_to_item):
                scenario, tc = future_to_item[future]
                try:
                    result = future.result(timeout=self.timeout + 30)
                except TimeoutError:
                    result = {
                        "scenario_name": scenario.name,
                        "scenario_description": scenario.description,
                        "scenario_difficulty": scenario.difficulty,
                        "prompt": tc.prompt,
                        "response": "",
                        "passed": False,
                        "score": 0.0,
                        "grade": "F",
                        "response_time": self.timeout,
                        "feedback": "Test timed out",
                        "error": "TimeoutError",
                    }
                except Exception as exc:
                    result = {
                        "scenario_name": scenario.name,
                        "scenario_description": scenario.description,
                        "scenario_difficulty": scenario.difficulty,
                        "prompt": tc.prompt,
                        "response": "",
                        "passed": False,
                        "score": 0.0,
                        "grade": "F",
                        "response_time": 0.0,
                        "feedback": f"Unexpected error: {exc}",
                        "error": str(exc),
                    }

                results.append(result)
                completed += 1

                if progress_callback:
                    progress_callback(completed, total, result)

                if self.verbose:
                    status = "PASS" if result["passed"] else "FAIL"
                    print(f"  [{completed}/{total}] {scenario.name}: "
                          f"{status} (score={result['score']}, "
                          f"time={result['response_time']}s)")

        end_time = time.monotonic()
        total_time = end_time - start_time

        summary = self.scorer.summarize_results(results)
        summary["total_time"] = round(total_time, 2)
        summary["total_time_formatted"] = format_duration(total_time)

        report: Dict[str, Any] = {
            "metadata": {
                "model": self.provider.model,
                "provider": self.provider.__class__.__name__,
                "total_tests": total,
                "cases_per_scenario": cases_per_scenario,
                "max_workers": self.max_workers,
                "timeout": self.timeout,
                "timestamp": timestamp(),
                "duration_seconds": round(total_time, 2),
            },
            "results": results,
            "summary": summary,
        }

        if self.verbose:
            self._print_summary(summary)

        return report

    def _run_with_retry(
        self,
        scenario: Scenario,
        test_case: TestCase,
    ) -> Dict[str, Any]:
        """Run a single test with retry logic."""
        last_error: Optional[Exception] = None

        for attempt in range(1, self.max_retries + 1):
            try:
                result = self.runner.run_single(scenario, test_case, self.timeout)
                # If the test passed or the error is not retryable, return immediately
                if result["passed"] or result.get("error") is None:
                    return result
                # Only retry on LLM call failures
                if "LLM call failed" not in result.get("feedback", ""):
                    return result
                last_error = Exception(result["error"])
            except Exception as exc:
                last_error = exc

        # All retries exhausted
        return {
            "scenario_name": scenario.name,
            "scenario_description": scenario.description,
            "scenario_difficulty": scenario.difficulty,
            "prompt": test_case.prompt,
            "response": "",
            "passed": False,
            "score": 0.0,
            "grade": "F",
            "response_time": self.timeout,
            "feedback": f"All {self.max_retries} retries failed: {last_error}",
            "error": str(last_error),
        }

    @staticmethod
    def _print_summary(summary: Dict[str, Any]) -> None:
        """Print a formatted summary to stdout."""
        print(f"\n{'='*60}")
        print(f"  BENCHMARK RESULTS")
        print(f"{'='*60}")
        print(f"  Total tests:  {summary['total']}")
        print(f"  Passed:       {summary['passed']}")
        print(f"  Failed:       {summary['failed']}")
        print(f"  Pass rate:    {summary['pass_rate']}%")
        print(f"  Avg score:    {summary['avg_score']}")
        print(f"  Grade:        {summary['grade']}")
        print(f"  Avg time:     {summary['avg_response_time']}s")
        print(f"  Total time:   {summary.get('total_time_formatted', 'N/A')}")
        print(f"{'='*60}")

        if summary.get("by_scenario"):
            print(f"\n  Per-Scenario Breakdown:")
            print(f"  {'-'*56}")
            for name, data in summary["by_scenario"].items():
                print(f"  {name:<25} {data['avg_score']:>6.1f}  "
                      f"{data['passed']}/{data['total']}  "
                      f"grade={data['grade']}")
            print(f"  {'-'*56}")
