"""Report generation modules for AgentBench-CLI."""

from agentbench.report.json_report import JSONReport
from agentbench.report.csv_report import CSVReport
from agentbench.report.md_report import MarkdownReport
from agentbench.report.html_report import HTMLReport

REPORTERS = {
    "json": JSONReport,
    "csv": CSVReport,
    "markdown": MarkdownReport,
    "md": MarkdownReport,
    "html": HTMLReport,
}


def get_reporter(fmt: str):
    """Return a report generator instance for the given format.

    Raises ``ValueError`` for unknown formats.
    """
    fmt_lower = fmt.lower()
    if fmt_lower not in REPORTERS:
        available = ", ".join(sorted(REPORTERS.keys()))
        raise ValueError(f"Unknown report format '{fmt}'. Available: {available}")
    return REPORTERS[fmt_lower]()


__all__ = [
    "JSONReport",
    "CSVReport",
    "MarkdownReport",
    "HTMLReport",
    "REPORTERS",
    "get_reporter",
]
