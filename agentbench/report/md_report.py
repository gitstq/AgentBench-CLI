"""Markdown report generator."""

from typing import Any, Dict

from agentbench.utils.helpers import ensure_dir, format_duration, grade_from_score


class MarkdownReport:
    """Generate a Markdown report from benchmark results."""

    def generate(self, report: Dict[str, Any], output_path: str) -> str:
        """Write the report as Markdown to *output_path*.

        Returns the absolute path of the written file.
        """
        ensure_dir(output_path)
        content = self.to_string(report)
        with open(output_path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return output_path

    def to_string(self, report: Dict[str, Any]) -> str:
        """Return the report as a Markdown string."""
        lines: list = []
        meta = report.get("metadata", {})
        summary = report.get("summary", {})

        # Header
        lines.append("# AgentBench Report")
        lines.append("")
        lines.append(f"**Model:** {meta.get('model', 'N/A')}")
        lines.append(f"**Provider:** {meta.get('provider', 'N/A')}")
        lines.append(f"**Date:** {meta.get('timestamp', 'N/A')}")
        lines.append(f"**Duration:** {summary.get('total_time_formatted', 'N/A')}")
        lines.append("")

        # Summary
        lines.append("## Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Total Tests | {summary.get('total', 0)} |")
        lines.append(f"| Passed | {summary.get('passed', 0)} |")
        lines.append(f"| Failed | {summary.get('failed', 0)} |")
        lines.append(f"| Pass Rate | {summary.get('pass_rate', 0)}% |")
        lines.append(f"| Average Score | {summary.get('avg_score', 0)} |")
        lines.append(f"| Grade | **{summary.get('grade', 'F')}** |")
        lines.append(f"| Avg Response Time | {summary.get('avg_response_time', 0)}s |")
        lines.append("")

        # Per-scenario breakdown
        by_scenario = summary.get("by_scenario", {})
        if by_scenario:
            lines.append("## Scenario Breakdown")
            lines.append("")
            lines.append("| Scenario | Avg Score | Passed | Grade | Avg Time |")
            lines.append("|----------|-----------|--------|-------|----------|")
            for name, data in by_scenario.items():
                lines.append(
                    f"| {name} | {data.get('avg_score', 0)} | "
                    f"{data.get('passed', 0)}/{data.get('total', 0)} | "
                    f"{data.get('grade', 'F')} | "
                    f"{data.get('avg_time', 0)}s |"
                )
            lines.append("")

        # Detailed results
        results = report.get("results", [])
        if results:
            lines.append("## Detailed Results")
            lines.append("")
            for i, r in enumerate(results, 1):
                status = "PASS" if r.get("passed") else "FAIL"
                lines.append(f"### {i}. {r.get('scenario_name', 'Unknown')}")
                lines.append("")
                lines.append(f"- **Status:** {status}")
                lines.append(f"- **Score:** {r.get('score', 0)} ({r.get('grade', 'F')})")
                lines.append(f"- **Difficulty:** {r.get('scenario_difficulty', 'N/A')}")
                lines.append(f"- **Response Time:** {r.get('response_time', 0)}s")
                lines.append(f"- **Feedback:** {r.get('feedback', 'N/A')}")
                if r.get("error"):
                    lines.append(f"- **Error:** {r.get('error')}")
                lines.append("")

        return "\n".join(lines)
