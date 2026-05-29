"""Tests for the core engine, scorer, and scenarios."""

import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Add the parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agentbench.core.engine import BenchmarkEngine
from agentbench.core.runner import TestRunner
from agentbench.core.scorer import Scorer
from agentbench.scenarios import get_all_scenarios, get_scenario_by_name
from agentbench.scenarios.base import Scenario, TestCase, ScenarioResult
from agentbench.utils.helpers import (
    grade_from_score,
    format_duration,
    progress_bar,
    color_text,
    truncate,
    extract_code_blocks,
    extract_json_from_response,
    match_keywords,
    regex_match,
    Timer,
    safe_json_loads,
)


class TestHelpers(unittest.TestCase):
    """Test utility helper functions."""

    def test_grade_from_score(self):
        self.assertEqual(grade_from_score(97), "S")
        self.assertEqual(grade_from_score(95), "S")
        self.assertEqual(grade_from_score(90), "A")
        self.assertEqual(grade_from_score(85), "A")
        self.assertEqual(grade_from_score(75), "B")
        self.assertEqual(grade_from_score(70), "B")
        self.assertEqual(grade_from_score(60), "C")
        self.assertEqual(grade_from_score(55), "C")
        self.assertEqual(grade_from_score(45), "D")
        self.assertEqual(grade_from_score(40), "D")
        self.assertEqual(grade_from_score(30), "F")
        self.assertEqual(grade_from_score(0), "F")

    def test_format_duration(self):
        self.assertEqual(format_duration(0.5), "500ms")
        self.assertEqual(format_duration(1.5), "1.50s")
        self.assertEqual(format_duration(90.0), "1m 30.0s")
        self.assertEqual(format_duration(150.0), "2m 30.0s")

    def test_progress_bar(self):
        bar = progress_bar(5, 10, width=20)
        self.assertIn("[", bar)
        self.assertIn("]", bar)
        self.assertIn("50%", bar)

    def test_truncate(self):
        self.assertEqual(truncate("hello", 10), "hello")
        result = truncate("a" * 100, 10, suffix="..")
        self.assertTrue(result.endswith(".."))
        self.assertTrue(len(result) <= 10)

    def test_extract_code_blocks(self):
        text = '```python\nprint("hello")\n```'
        blocks = extract_code_blocks(text)
        self.assertEqual(len(blocks), 1)
        self.assertIn('print("hello")', blocks[0])

    def test_extract_json_from_response(self):
        text = '{"key": "value"}'
        result = extract_json_from_response(text)
        self.assertIsNotNone(result)
        self.assertEqual(result["key"], "value")

    def test_extract_json_from_code_block(self):
        text = 'Here is the JSON:\n```json\n{"name": "test"}\n```'
        result = extract_json_from_response(text)
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "test")

    def test_match_keywords(self):
        matched, total = match_keywords("Hello World Python", ["hello", "python", "java"])
        self.assertEqual(matched, 2)
        self.assertEqual(total, 3)

    def test_regex_match(self):
        self.assertTrue(regex_match("score is 95", r"\d{2,3}"))
        self.assertFalse(regex_match("no numbers", r"\d+"))

    def test_safe_json_loads(self):
        self.assertEqual(safe_json_loads('{"a": 1}'), {"a": 1})
        self.assertEqual(safe_json_loads("invalid", {}), {})

    def test_timer(self):
        with Timer() as t:
            pass
        self.assertGreaterEqual(t.elapsed, 0)

    def test_color_text(self):
        result = color_text("test", "red")
        self.assertIn("\033[", result)
        self.assertIn("test", result)


class TestScorer(unittest.TestCase):
    """Test the scoring system."""

    def setUp(self):
        self.scorer = Scorer()

    def test_score_accuracy_passed(self):
        score = self.scorer.score_accuracy(True, 85.0)
        self.assertEqual(score, 85.0)

    def test_score_accuracy_failed(self):
        score = self.scorer.score_accuracy(False, 80.0)
        self.assertEqual(score, 40.0)

    def test_score_response_time_fast(self):
        score = self.scorer.score_response_time(2.0)
        self.assertEqual(score, 100.0)

    def test_score_response_time_slow(self):
        score = self.scorer.score_response_time(60.0)
        self.assertLess(score, 50.0)

    def test_composite_score(self):
        score = self.scorer.composite_score(True, 90.0, 3.0)
        self.assertGreater(score, 80.0)
        self.assertLessEqual(score, 100.0)

    def test_grade(self):
        self.assertEqual(self.scorer.grade(97), "S")
        self.assertEqual(self.scorer.grade(50), "D")

    def test_summarize_empty(self):
        summary = self.scorer.summarize_results([])
        self.assertEqual(summary["total"], 0)
        self.assertEqual(summary["grade"], "F")

    def test_summarize_results(self):
        results = [
            {"passed": True, "score": 90.0, "response_time": 2.0, "scenario_name": "test1"},
            {"passed": False, "score": 30.0, "response_time": 5.0, "scenario_name": "test2"},
            {"passed": True, "score": 80.0, "response_time": 3.0, "scenario_name": "test1"},
        ]
        summary = self.scorer.summarize_results(results)
        self.assertEqual(summary["total"], 3)
        self.assertEqual(summary["passed"], 2)
        self.assertEqual(summary["failed"], 1)
        self.assertAlmostEqual(summary["avg_score"], 66.67, places=1)
        self.assertIn("test1", summary["by_scenario"])


class TestScenarios(unittest.TestCase):
    """Test scenario loading and basic validation."""

    def test_get_all_scenarios(self):
        scenarios = get_all_scenarios()
        self.assertGreaterEqual(len(scenarios), 10)

    def test_scenario_has_required_fields(self):
        scenarios = get_all_scenarios()
        for s in scenarios:
            self.assertTrue(hasattr(s, "name"))
            self.assertTrue(hasattr(s, "description"))
            self.assertTrue(hasattr(s, "difficulty"))
            self.assertIn(s.difficulty, ["easy", "medium", "hard"])

    def test_scenario_has_test_cases(self):
        scenarios = get_all_scenarios()
        for s in scenarios:
            self.assertGreaterEqual(len(s.test_cases), 3,
                                    f"Scenario '{s.name}' has fewer than 3 test cases")

    def test_scenario_generate_prompt(self):
        scenarios = get_all_scenarios()
        for s in scenarios:
            prompt = s.generate_prompt()
            self.assertIsInstance(prompt, str)
            self.assertTrue(len(prompt) > 10)

    def test_scenario_validate_response(self):
        scenarios = get_all_scenarios()
        for s in scenarios:
            result = s.validate_response("I don't know the answer to this question.")
            self.assertIsInstance(result, ScenarioResult)
            self.assertIsInstance(result.passed, bool)
            self.assertIsInstance(result.score, float)
            self.assertIsInstance(result.feedback, str)

    def test_get_scenario_by_name(self):
        s = get_scenario_by_name("code_generation")
        self.assertEqual(s.name, "code_generation")

    def test_get_scenario_by_name_case_insensitive(self):
        s = get_scenario_by_name("Code_Generation")
        self.assertEqual(s.name, "code_generation")

    def test_get_scenario_by_name_invalid(self):
        with self.assertRaises(ValueError):
            get_scenario_by_name("nonexistent_scenario")

    def test_test_case_fields(self):
        scenarios = get_all_scenarios()
        for s in scenarios:
            for tc in s.test_cases:
                self.assertIsInstance(tc.prompt, str)
                self.assertTrue(len(tc.prompt) > 0)
                self.assertIsInstance(tc.expected_keywords, list)
                self.assertIsInstance(tc.metadata, dict)


class TestReporters(unittest.TestCase):
    """Test report generation."""

    def setUp(self):
        self.sample_report = {
            "metadata": {
                "model": "test-model",
                "provider": "TestProvider",
                "timestamp": "2025-01-01T00:00:00Z",
                "duration_seconds": 10.0,
            },
            "results": [
                {
                    "scenario_name": "code_generation",
                    "scenario_description": "Test code gen",
                    "scenario_difficulty": "medium",
                    "prompt": "Write a function",
                    "response": "def foo(): pass",
                    "passed": True,
                    "score": 85.0,
                    "grade": "A",
                    "response_time": 2.5,
                    "feedback": "Good",
                    "error": None,
                },
                {
                    "scenario_name": "math",
                    "scenario_description": "Test math",
                    "scenario_difficulty": "medium",
                    "prompt": "What is 2+2?",
                    "response": "4",
                    "passed": True,
                    "score": 95.0,
                    "grade": "S",
                    "response_time": 1.0,
                    "feedback": "Correct",
                    "error": None,
                },
            ],
            "summary": {
                "total": 2,
                "passed": 2,
                "failed": 0,
                "pass_rate": 100.0,
                "avg_score": 90.0,
                "avg_response_time": 1.75,
                "grade": "A",
                "total_time": 10.0,
                "total_time_formatted": "10.00s",
                "by_scenario": {
                    "code_generation": {
                        "total": 1, "passed": 1,
                        "avg_score": 85.0, "avg_time": 2.5, "grade": "A",
                    },
                    "math": {
                        "total": 1, "passed": 1,
                        "avg_score": 95.0, "avg_time": 1.0, "grade": "S",
                    },
                },
            },
        }

    def test_json_report(self):
        from agentbench.report.json_report import JSONReport
        reporter = JSONReport()
        output = reporter.to_string(self.sample_report)
        data = json.loads(output)
        self.assertEqual(data["metadata"]["model"], "test-model")
        self.assertEqual(len(data["results"]), 2)

    def test_csv_report(self):
        from agentbench.report.csv_report import CSVReport
        reporter = CSVReport()
        output = reporter.to_string(self.sample_report)
        lines = output.strip().split("\n")
        self.assertEqual(len(lines), 3)  # header + 2 rows
        self.assertIn("scenario_name", lines[0])

    def test_markdown_report(self):
        from agentbench.report.md_report import MarkdownReport
        reporter = MarkdownReport()
        output = reporter.to_string(self.sample_report)
        self.assertIn("# AgentBench Report", output)
        self.assertIn("## Summary", output)
        self.assertIn("code_generation", output)

    def test_html_report(self):
        from agentbench.report.html_report import HTMLReport
        reporter = HTMLReport()
        output = reporter.to_string(self.sample_report)
        self.assertIn("<!DOCTYPE html>", output)
        self.assertIn("AgentBench Report", output)
        self.assertIn("</html>", output)


class TestCLI(unittest.TestCase):
    """Test CLI argument parsing."""

    def test_version(self):
        from agentbench.cli import build_parser
        parser = build_parser()
        with self.assertRaises(SystemExit) as cm:
            parser.parse_args(["--version"])
        self.assertEqual(cm.exception.code, 0)

    def test_no_command(self):
        from agentbench.cli import build_parser, main
        result = main([])
        self.assertEqual(result, 0)

    def test_list_command(self):
        from agentbench.cli import main
        result = main(["list"])
        self.assertEqual(result, 0)

    def test_run_missing_args(self):
        from agentbench.cli import main
        with self.assertRaises(SystemExit):
            main(["run"])

    def test_compare_missing_args(self):
        from agentbench.cli import main
        with self.assertRaises(SystemExit):
            main(["compare"])


if __name__ == "__main__":
    unittest.main()
