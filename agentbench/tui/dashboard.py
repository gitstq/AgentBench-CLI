"""Interactive TUI dashboard for AgentBench-CLI.

Uses ANSI escape codes for color and formatting (cross-platform
compatible, no curses dependency).
"""

import sys
import time
from typing import Any, Callable, Dict, List, Optional

from agentbench.utils.helpers import (
    color_text,
    progress_bar,
    format_duration,
    grade_from_score,
    is_stdout_tty,
)


class Dashboard:
    """Terminal-based dashboard for real-time benchmark progress.

    Features:
    - Real-time progress bar with color
    - Per-test status updates
    - Live summary statistics
    - Final results table
    """

    # ANSI clear line
    _CLR = "\033[2K\r"

    def __init__(self, total: int, use_color: Optional[bool] = None) -> None:
        self.total = total
        self.completed = 0
        self.passed = 0
        self.failed = 0
        self.scores: List[float] = []
        self.times: List[float] = []
        self.results: List[Dict[str, Any]] = []
        self.use_color = use_color if use_color is not None else is_stdout_tty()

    def _c(self, text: str, color: str) -> str:
        """Apply color if enabled."""
        if self.use_color:
            return color_text(text, color)
        return text

    def update(self, current: int, total: int, result: Dict[str, Any]) -> None:
        """Update the dashboard with a new result.

        This method is designed to be used as a progress callback.
        """
        self.completed = current
        self.results.append(result)

        if result.get("passed", False):
            self.passed += 1
        else:
            self.failed += 1

        self.scores.append(result.get("score", 0.0))
        self.times.append(result.get("response_time", 0.0))

        self._render_progress(result)

    def _render_progress(self, result: Dict[str, Any]) -> None:
        """Render the current progress line."""
        scenario = result.get("scenario_name", "unknown")
        passed = result.get("passed", False)
        score = result.get("score", 0.0)
        resp_time = result.get("response_time", 0.0)
        grade = result.get("grade", "F")

        # Status icon
        if passed:
            icon = self._c("PASS", "green")
        else:
            icon = self._c("FAIL", "red")

        # Progress bar
        bar = progress_bar(self.completed, self.total, width=30)

        # Grade color
        grade_colors = {"S": "yellow", "A": "green", "B": "blue", "C": "cyan", "D": "red", "F": "red"}
        grade_str = self._c(grade, grade_colors.get(grade, "white"))

        # Build the progress line
        line = (
            f"  {bar}  "
            f"[{icon}] "
            f"{scenario:<25}  "
            f"score={score:>5.1f}  "
            f"grade={grade_str}  "
            f"time={resp_time:>6.2f}s"
        )

        sys.stdout.write(f"{self._CLR}{line}")
        sys.stdout.flush()

    def finish(self) -> None:
        """Print the final summary after all tests complete."""
        sys.stdout.write("\n")
        self._print_summary()

    def _print_summary(self) -> None:
        """Print a formatted summary table."""
        if not self.results:
            print("  No results to display.")
            return

        avg_score = sum(self.scores) / len(self.scores) if self.scores else 0
        avg_time = sum(self.times) / len(self.times) if self.times else 0
        pass_rate = (self.passed / self.total * 100) if self.total else 0
        grade = grade_from_score(avg_score)

        grade_colors = {"S": "yellow", "A": "green", "B": "blue", "C": "cyan", "D": "red", "F": "red"}
        grade_str = self._c(f"  {grade}", grade_colors.get(grade, "white"))

        print()
        print(self._c("  " + "=" * 58, "bold"))
        print(self._c("  BENCHMARK COMPLETE", "bold"))
        print(self._c("  " + "=" * 58, "bold"))
        print(f"  Total:   {self.total}")
        print(f"  Passed:  {self._c(str(self.passed), 'green')}")
        print(f"  Failed:  {self._c(str(self.failed), 'red')}")
        print(f"  Rate:    {pass_rate:.1f}%")
        print(f"  Score:   {avg_score:.1f}")
        print(f"  Grade:  {grade_str}")
        print(f"  Avg Time: {format_duration(avg_time)}")
        print(self._c("  " + "=" * 58, "bold"))

        # Per-scenario summary
        scenario_stats: Dict[str, Dict[str, Any]] = {}
        for r in self.results:
            name = r.get("scenario_name", "unknown")
            if name not in scenario_stats:
                scenario_stats[name] = {"scores": [], "passed": 0, "total": 0}
            scenario_stats[name]["scores"].append(r.get("score", 0))
            scenario_stats[name]["total"] += 1
            if r.get("passed"):
                scenario_stats[name]["passed"] += 1

        if scenario_stats:
            print()
            print(self._c("  Per-Scenario Results:", "bold"))
            print(f"  {'-' * 56}")
            for name, data in scenario_stats.items():
                s_avg = sum(data["scores"]) / len(data["scores"]) if data["scores"] else 0
                g = grade_from_score(s_avg)
                g_color = grade_colors.get(g, "white")
                g_str = self._c(g, g_color)
                print(f"  {name:<25} avg={s_avg:>5.1f}  "
                      f"{data['passed']}/{data['total']}  grade={g_str}")
            print(f"  {'-' * 56}")

    @staticmethod
    def display_welcome(model: str, provider: str, total: int) -> None:
        """Display a welcome banner before benchmark starts."""
        use_color = is_stdout_tty()
        c = color_text if use_color else lambda t, _: t

        print()
        print(c("  ╔══════════════════════════════════════════════════╗", "cyan"))
        print(c("  ║           AgentBench-CLI v1.0.0                 ║", "cyan"))
        print(c("  ║     AI Agent Skill Testing & Benchmark          ║", "cyan"))
        print(c("  ╚══════════════════════════════════════════════════╝", "cyan"))
        print()
        print(f"  Model:    {model}")
        print(f"  Provider: {provider}")
        print(f"  Tests:    {total}")
        print()

    @staticmethod
    def display_scenarios(scenarios: list) -> None:
        """Display a list of available scenarios."""
        use_color = is_stdout_tty()
        c = color_text if use_color else lambda t, _: t

        print(c("  Available Test Scenarios:", "bold"))
        print(f"  {'=' * 60}")
        for s in scenarios:
            diff_colors = {"easy": "green", "medium": "yellow", "hard": "red"}
            diff_color = diff_colors.get(s.difficulty, "white")
            num_cases = len(s.test_cases)
            print(f"  {c(s.name, 'cyan'):<25} "
                  f"[{c(s.difficulty, diff_color):<6}]  "
                  f"{s.description}  "
                  f"({num_cases} cases)")
        print(f"  {'=' * 60}")
        print(f"  Total: {len(scenarios)} scenarios")
