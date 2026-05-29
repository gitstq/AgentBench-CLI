"""HTML report generator with inline CSS styling."""

from typing import Any, Dict

from agentbench.utils.helpers import ensure_dir, format_duration


class HTMLReport:
    """Generate a styled HTML report from benchmark results."""

    def generate(self, report: Dict[str, Any], output_path: str) -> str:
        """Write the report as HTML to *output_path*.

        Returns the absolute path of the written file.
        """
        ensure_dir(output_path)
        content = self.to_string(report)
        with open(output_path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return output_path

    def to_string(self, report: Dict[str, Any]) -> str:
        """Return the report as a complete HTML document string."""
        meta = report.get("metadata", {})
        summary = report.get("summary", {})
        results = report.get("results", [])
        by_scenario = summary.get("by_scenario", {})

        # Build scenario rows
        scenario_rows = ""
        for name, data in by_scenario.items():
            grade = data.get("grade", "F")
            grade_color = self._grade_color(grade)
            scenario_rows += f"""
            <tr>
                <td>{name}</td>
                <td>{data.get('avg_score', 0)}</td>
                <td>{data.get('passed', 0)}/{data.get('total', 0)}</td>
                <td><span class="grade grade-{grade_color}">{grade}</span></td>
                <td>{data.get('avg_time', 0)}s</td>
            </tr>"""

        # Build detail rows
        detail_rows = ""
        for i, r in enumerate(results, 1):
            status = "pass" if r.get("passed") else "fail"
            status_class = "status-pass" if r.get("passed") else "status-fail"
            grade = r.get("grade", "F")
            grade_color = self._grade_color(grade)
            detail_rows += f"""
            <tr class="{status_class}">
                <td>{i}</td>
                <td>{r.get('scenario_name', 'Unknown')}</td>
                <td>{r.get('scenario_difficulty', 'N/A')}</td>
                <td class="{'text-pass' if r.get('passed') else 'text-fail'}">{status.upper()}</td>
                <td>{r.get('score', 0)}</td>
                <td><span class="grade grade-{grade_color}">{grade}</span></td>
                <td>{r.get('response_time', 0)}s</td>
                <td class="feedback">{r.get('feedback', 'N/A')}</td>
            </tr>"""

        grade = summary.get("grade", "F")
        grade_color = self._grade_color(grade)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AgentBench Report - {meta.get('model', 'N/A')}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f7fa;
            color: #333;
            line-height: 1.6;
            padding: 20px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{
            font-size: 2em;
            color: #1a1a2e;
            margin-bottom: 5px;
        }}
        .subtitle {{ color: #666; margin-bottom: 20px; }}
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }}
        .summary-card {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            text-align: center;
        }}
        .summary-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #1a1a2e;
        }}
        .summary-card .label {{
            font-size: 0.85em;
            color: #888;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .grade {{
            display: inline-block;
            padding: 2px 10px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        .grade-S {{ background: #ffd700; color: #333; }}
        .grade-A {{ background: #4caf50; color: white; }}
        .grade-B {{ background: #2196f3; color: white; }}
        .grade-C {{ background: #ff9800; color: white; }}
        .grade-D {{ background: #f44336; color: white; }}
        .grade-F {{ background: #9e9e9e; color: white; }}
        .section {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .section h2 {{
            font-size: 1.3em;
            color: #1a1a2e;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #eee;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background: #f8f9fa;
            font-weight: 600;
            color: #555;
            font-size: 0.85em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        tr:hover {{ background: #f8f9fa; }}
        .status-pass {{ }}
        .status-fail {{ background: #fff5f5; }}
        .text-pass {{ color: #4caf50; font-weight: 600; }}
        .text-fail {{ color: #f44336; font-weight: 600; }}
        .feedback {{ max-width: 300px; font-size: 0.85em; color: #666; }}
        .footer {{
            text-align: center;
            color: #aaa;
            font-size: 0.8em;
            margin-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>AgentBench Report</h1>
        <p class="subtitle">Model: {meta.get('model', 'N/A')} | Provider: {meta.get('provider', 'N/A')} | {meta.get('timestamp', 'N/A')}</p>

        <div class="summary-grid">
            <div class="summary-card">
                <div class="value">{summary.get('total', 0)}</div>
                <div class="label">Total Tests</div>
            </div>
            <div class="summary-card">
                <div class="value" style="color: #4caf50;">{summary.get('passed', 0)}</div>
                <div class="label">Passed</div>
            </div>
            <div class="summary-card">
                <div class="value" style="color: #f44336;">{summary.get('failed', 0)}</div>
                <div class="label">Failed</div>
            </div>
            <div class="summary-card">
                <div class="value">{summary.get('pass_rate', 0)}%</div>
                <div class="label">Pass Rate</div>
            </div>
            <div class="summary-card">
                <div class="value">{summary.get('avg_score', 0)}</div>
                <div class="label">Avg Score</div>
            </div>
            <div class="summary-card">
                <div class="value"><span class="grade grade-{grade_color}">{grade}</span></div>
                <div class="label">Grade</div>
            </div>
        </div>

        <div class="section">
            <h2>Scenario Breakdown</h2>
            <table>
                <thead>
                    <tr>
                        <th>Scenario</th>
                        <th>Avg Score</th>
                        <th>Passed</th>
                        <th>Grade</th>
                        <th>Avg Time</th>
                    </tr>
                </thead>
                <tbody>
                    {scenario_rows}
                </tbody>
            </table>
        </div>

        <div class="section">
            <h2>Detailed Results</h2>
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Scenario</th>
                        <th>Difficulty</th>
                        <th>Status</th>
                        <th>Score</th>
                        <th>Grade</th>
                        <th>Time</th>
                        <th>Feedback</th>
                    </tr>
                </thead>
                <tbody>
                    {detail_rows}
                </tbody>
            </table>
        </div>

        <div class="footer">
            Generated by AgentBench-CLI | Duration: {summary.get('total_time_formatted', 'N/A')}
        </div>
    </div>
</body>
</html>"""
        return html

    @staticmethod
    def _grade_color(grade: str) -> str:
        """Return a CSS class suffix for the given letter grade."""
        grade = grade.upper()
        if grade in ("S", "A", "B", "C", "D", "F"):
            return grade
        return "F"
