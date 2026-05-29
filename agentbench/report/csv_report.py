"""CSV report generator."""

import csv
import io
from typing import Any, Dict, List

from agentbench.utils.helpers import ensure_dir


class CSVReport:
    """Generate a CSV report from benchmark results."""

    FIELDNAMES: List[str] = [
        "scenario_name",
        "scenario_difficulty",
        "passed",
        "score",
        "grade",
        "response_time",
        "feedback",
        "error",
    ]

    def generate(self, report: Dict[str, Any], output_path: str) -> str:
        """Write benchmark results as CSV to *output_path*.

        Returns the absolute path of the written file.
        """
        ensure_dir(output_path)
        rows = self._build_rows(report)

        with open(output_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=self.FIELDNAMES, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)

        return output_path

    def to_string(self, report: Dict[str, Any]) -> str:
        """Return the report as a CSV string."""
        rows = self._build_rows(report)
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=self.FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        return output.getvalue()

    @staticmethod
    def _build_rows(report: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert the report results into flat row dicts."""
        rows = []
        for result in report.get("results", []):
            row = {
                "scenario_name": result.get("scenario_name", ""),
                "scenario_difficulty": result.get("scenario_difficulty", ""),
                "passed": result.get("passed", False),
                "score": result.get("score", 0.0),
                "grade": result.get("grade", "F"),
                "response_time": result.get("response_time", 0.0),
                "feedback": result.get("feedback", ""),
                "error": result.get("error", ""),
            }
            rows.append(row)
        return rows
