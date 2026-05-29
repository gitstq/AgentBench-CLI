"""JSON report generator."""

import json
from typing import Any, Dict

from agentbench.utils.helpers import ensure_dir


class JSONReport:
    """Generate a JSON report from benchmark results."""

    def generate(self, report: Dict[str, Any], output_path: str) -> str:
        """Write the full report dict as formatted JSON to *output_path*.

        Returns the absolute path of the written file.
        """
        ensure_dir(output_path)
        with open(output_path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False, default=str)
        return output_path

    def to_string(self, report: Dict[str, Any]) -> str:
        """Return the report as a JSON string."""
        return json.dumps(report, indent=2, ensure_ascii=False, default=str)
