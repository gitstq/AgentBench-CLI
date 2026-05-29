"""CLI entry point for AgentBench-CLI.

Usage:
    agentbench run --model <model> --api-key <key> [--api-base <url>] \
        [--provider <provider>] [--scenarios <list>] [--output <format>] \
        [--output-dir <dir>] [--cases <n>] [--workers <n>] [--timeout <s>] \
        [--verbose] [--no-color]

    agentbench list
    agentbench compare <report1> <report2>
    agentbench dashboard
"""

import argparse
import json
import os
import sys
from typing import List, Optional

from agentbench import __version__
from agentbench.llm import get_provider
from agentbench.scenarios import get_all_scenarios, get_scenario_by_name
from agentbench.core.engine import BenchmarkEngine
from agentbench.core.scorer import Scorer
from agentbench.report import get_reporter
from agentbench.tui.dashboard import Dashboard
from agentbench.utils.helpers import ensure_dir, timestamp, color_text, is_stdout_tty


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="agentbench",
        description="AgentBench-CLI: Lightweight Terminal AI Agent Skill Testing & Benchmark Engine",
        epilog="Examples:\n"
               "  agentbench run --model gpt-4 --api-key sk-xxx --provider openai\n"
               "  agentbench run --model glm-4 --api-key xxx --provider glm --scenarios code_generation,math\n"
               "  agentbench list\n"
               "  agentbench compare report1.json report2.json\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # --- run command ---
    run_parser = subparsers.add_parser("run", help="Run benchmark tests")
    run_parser.add_argument(
        "--model", "-m",
        required=True,
        help="Model name (e.g., gpt-4, claude-3-opus, glm-4)",
    )
    run_parser.add_argument(
        "--api-key", "-k",
        required=True,
        help="API key for the LLM provider",
    )
    run_parser.add_argument(
        "--api-base", "-b",
        default=None,
        help="Custom API base URL (for self-hosted or compatible endpoints)",
    )
    run_parser.add_argument(
        "--provider", "-p",
        default="openai",
        choices=["openai", "claude", "glm"],
        help="LLM provider backend (default: openai)",
    )
    run_parser.add_argument(
        "--scenarios", "-s",
        default=None,
        help="Comma-separated list of scenarios to run (default: all)",
    )
    run_parser.add_argument(
        "--output", "-o",
        default="json",
        choices=["json", "csv", "markdown", "md", "html"],
        help="Report output format (default: json)",
    )
    run_parser.add_argument(
        "--output-dir", "-d",
        default="./reports",
        help="Directory to save reports (default: ./reports)",
    )
    run_parser.add_argument(
        "--cases", "-c",
        type=int,
        default=1,
        help="Number of test cases per scenario (default: 1)",
    )
    run_parser.add_argument(
        "--workers", "-w",
        type=int,
        default=4,
        help="Max concurrent workers (default: 4)",
    )
    run_parser.add_argument(
        "--timeout", "-t",
        type=float,
        default=120.0,
        help="Timeout per test in seconds (default: 120)",
    )
    run_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        default=False,
        help="Enable verbose output",
    )
    run_parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable colored output",
    )
    run_parser.add_argument(
        "--max-retries",
        type=int,
        default=2,
        help="Max retries per test on failure (default: 2)",
    )

    # --- list command ---
    list_parser = subparsers.add_parser("list", help="List all available test scenarios")

    # --- compare command ---
    compare_parser = subparsers.add_parser("compare", help="Compare two benchmark reports")
    compare_parser.add_argument(
        "report1",
        help="Path to the first report file (JSON)",
    )
    compare_parser.add_argument(
        "report2",
        help="Path to the second report file (JSON)",
    )

    # --- dashboard command ---
    dash_parser = subparsers.add_parser("dashboard", help="Launch interactive TUI dashboard")
    dash_parser.add_argument(
        "--report", "-r",
        default=None,
        help="Load an existing report into the dashboard",
    )

    return parser


def cmd_run(args: argparse.Namespace) -> int:
    """Execute the 'run' command."""
    # Resolve scenarios
    all_scenarios = get_all_scenarios()
    if args.scenarios:
        names = [s.strip() for s in args.scenarios.split(",")]
        scenarios = []
        for name in names:
            try:
                scenarios.append(get_scenario_by_name(name))
            except ValueError as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 1
    else:
        scenarios = all_scenarios

    # Count total tests
    total_tests = sum(min(args.cases, len(s.test_cases)) for s in scenarios)
    if total_tests == 0:
        print("Error: No test cases to run.", file=sys.stderr)
        return 1

    # Create LLM provider
    try:
        provider_cls = get_provider(args.provider)
        provider = provider_cls(
            model=args.model,
            api_key=args.api_key,
            api_base=args.api_base,
            timeout=args.timeout,
            max_retries=args.max_retries,
        )
    except Exception as exc:
        print(f"Error creating provider: {exc}", file=sys.stderr)
        return 1

    # Show welcome
    use_color = not args.no_color
    Dashboard.display_welcome(args.model, args.provider, total_tests)

    # Create engine
    engine = BenchmarkEngine(
        provider=provider,
        max_workers=args.workers,
        timeout=args.timeout,
        max_retries=args.max_retries,
        verbose=args.verbose,
    )

    # Create dashboard for progress
    dashboard = Dashboard(total=total_tests, use_color=use_color)

    # Run benchmark
    try:
        report = engine.run(
            scenarios=scenarios,
            cases_per_scenario=args.cases,
            progress_callback=dashboard.update,
        )
    except KeyboardInterrupt:
        print("\n\nBenchmark interrupted by user.")
        return 130

    dashboard.finish()

    # Generate report
    ensure_dir(args.output_dir)
    ext_map = {"json": "json", "csv": "csv", "markdown": "md", "md": "md", "html": "html"}
    ext = ext_map.get(args.output, "json")
    timestamp_str = timestamp().replace(":", "-").replace(".", "-")[:19]
    filename = f"agentbench_{args.model}_{timestamp_str}.{ext}"
    output_path = os.path.join(args.output_dir, filename)

    try:
        reporter = get_reporter(args.output)
        reporter.generate(report, output_path)
        print(f"\n  Report saved to: {output_path}")
    except Exception as exc:
        print(f"\n  Warning: Failed to save report: {exc}", file=sys.stderr)

    # Print final grade
    grade = report["summary"].get("grade", "F")
    avg_score = report["summary"].get("avg_score", 0)
    c = color_text if use_color else lambda t, _: t
    print()
    if avg_score >= 85:
        print(c(f"  Final Grade: {grade} (Excellent!)", "green"))
    elif avg_score >= 70:
        print(c(f"  Final Grade: {grade} (Good)", "blue"))
    elif avg_score >= 55:
        print(c(f"  Final Grade: {grade} (Fair)", "yellow"))
    else:
        print(c(f"  Final Grade: {grade} (Needs Improvement)", "red"))
    print()

    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """Execute the 'list' command."""
    scenarios = get_all_scenarios()
    Dashboard.display_scenarios(scenarios)
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    """Execute the 'compare' command."""
    # Load reports
    reports = []
    for path in [args.report1, args.report2]:
        if not os.path.isfile(path):
            print(f"Error: Report file not found: {path}", file=sys.stderr)
            return 1
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            reports.append(data)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"Error loading report '{path}': {exc}", file=sys.stderr)
            return 1

    r1, r2 = reports
    s1 = r1.get("summary", {})
    s2 = r2.get("summary", {})
    m1 = r1.get("metadata", {})
    m2 = r2.get("metadata", {})

    use_color = is_stdout_tty()
    c = color_text if use_color else lambda t, _: t

    print()
    print(c("  " + "=" * 60, "bold"))
    print(c("  REPORT COMPARISON", "bold"))
    print(c("  " + "=" * 60, "bold"))
    print()

    # Header comparison
    print(f"  {'Metric':<25} {'Report 1':<18} {'Report 2':<18}")
    print(f"  {'-' * 60}")
    print(f"  {'Model':<25} {m1.get('model', 'N/A'):<18} {m2.get('model', 'N/A'):<18}")
    print(f"  {'Provider':<25} {m1.get('provider', 'N/A'):<18} {m2.get('provider', 'N/A'):<18}")
    print(f"  {'Total Tests':<25} {s1.get('total', 0):<18} {s2.get('total', 0):<18}")
    print(f"  {'Passed':<25} {s1.get('passed', 0):<18} {s2.get('passed', 0):<18}")
    print(f"  {'Failed':<25} {s1.get('failed', 0):<18} {s2.get('failed', 0):<18}")
    print(f"  {'Pass Rate':<25} {s1.get('pass_rate', 0)}%{'':<13} {s2.get('pass_rate', 0)}%")
    print(f"  {'Avg Score':<25} {s1.get('avg_score', 0):<18} {s2.get('avg_score', 0):<18}")
    print(f"  {'Grade':<25} {s1.get('grade', 'F'):<18} {s2.get('grade', 'F'):<18}")
    print(f"  {'Avg Response Time':<25} {s1.get('avg_response_time', 0)}s{'':<13} {s2.get('avg_response_time', 0)}s")
    print()

    # Score difference
    diff = s2.get("avg_score", 0) - s1.get("avg_score", 0)
    if diff > 0:
        print(c(f"  Report 2 is {diff:.1f} points higher", "green"))
    elif diff < 0:
        print(c(f"  Report 1 is {abs(diff):.1f} points higher", "green"))
    else:
        print("  Both reports have the same average score")
    print()

    # Per-scenario comparison
    by1 = s1.get("by_scenario", {})
    by2 = s2.get("by_scenario", {})
    all_names = sorted(set(list(by1.keys()) + list(by2.keys())))

    if all_names:
        print(c("  Per-Scenario Comparison:", "bold"))
        print(f"  {'-' * 60}")
        print(f"  {'Scenario':<25} {'Report 1':<12} {'Report 2':<12} {'Diff':<10}")
        for name in all_names:
            d1 = by1.get(name, {})
            d2 = by2.get(name, {})
            score1 = d1.get("avg_score", 0)
            score2 = d2.get("avg_score", 0)
            delta = score2 - score1
            delta_str = f"+{delta:.1f}" if delta > 0 else f"{delta:.1f}"
            if delta > 0:
                delta_str = c(delta_str, "green")
            elif delta < 0:
                delta_str = c(delta_str, "red")
            print(f"  {name:<25} {score1:<12.1f} {score2:<12.1f} {delta_str:<10}")
        print(f"  {'-' * 60}")
    print()

    return 0


def cmd_dashboard(args: argparse.Namespace) -> int:
    """Execute the 'dashboard' command."""
    if args.report:
        if not os.path.isfile(args.report):
            print(f"Error: Report file not found: {args.report}", file=sys.stderr)
            return 1
        try:
            with open(args.report, "r", encoding="utf-8") as fh:
                report = json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"Error loading report: {exc}", file=sys.stderr)
            return 1

        summary = report.get("summary", {})
        results = report.get("results", [])
        meta = report.get("metadata", {})

        total = summary.get("total", len(results))
        dashboard = Dashboard(total=total)

        Dashboard.display_welcome(
            meta.get("model", "N/A"),
            meta.get("provider", "N/A"),
            total,
        )

        # Replay results through dashboard
        for i, r in enumerate(results, 1):
            dashboard.update(i, total, r)
            time.sleep(0.05)  # Slight delay for visual effect

        dashboard.finish()
        return 0
    else:
        print("  No report specified. Use --report <path> to load a report.")
        print("  Or use 'agentbench run' to generate a new report.")
        return 0


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    commands = {
        "run": cmd_run,
        "list": cmd_list,
        "compare": cmd_compare,
        "dashboard": cmd_dashboard,
    }

    handler = commands.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return handler(args)
    except KeyboardInterrupt:
        print("\nInterrupted.")
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        if os.environ.get("AGENTBENCH_DEBUG"):
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
