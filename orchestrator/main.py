"""CLI entry point for AI Analytics Orchestrator."""

import argparse
import json
import sys
from typing import Optional, Dict, Any

from .workflows import WorkflowRunner
from .config import load_config, config
from .alerting import create_alerter
from .scheduler import CheckScheduler


def print_pretty_output(result: Dict[str, Any]) -> None:
    """Print formatted console output.
    
    Args:
        result: Consistency check result dictionary
    """
    print("\n" + "="*80)
    print("  JIRA CONSISTENCY CHECK RESULTS")
    print("="*80)
    
    # Status Breakdown
    status_breakdown = result.get("status_breakdown", {})
    if status_breakdown:
        print("\n📊 STATUS BREAKDOWN:")
        print("-" * 80)
        
        total = status_breakdown.pop("TOTAL", 0)
        for status, count in sorted(status_breakdown.items()):
            print(f"  {status:.<30} {count:>5}")
        print("-" * 80)
        print(f"  {'TOTAL':.<30} {total:>5}")
    
    # Inconsistencies
    inconsistencies = result.get("inconsistencies", [])
    if inconsistencies:
        print("\n⚠️  INCONSISTENCIES DETECTED:")
        print("-" * 80)
        for inc in inconsistencies:
            severity = inc.get("severity", "unknown").upper()
            severity_icon = {
                "CRITICAL": "🔴",
                "HIGH": "🟠",
                "MEDIUM": "🟡",
                "LOW": "🟢"
            }.get(severity, "⚪")
            
            print(f"\n  {severity_icon} [{severity}] {inc.get('status', 'Unknown')}")
            print(f"     Jira Count:     {inc.get('jira_count', 0)}")
            print(f"     Expected Count: {inc.get('expected_count', 0)}")
            print(f"     Difference:     {inc.get('difference', 0):+d}")
    else:
        print("\n✅ NO INCONSISTENCIES DETECTED")
        print("   All status counts match expected values.")
    
    # Metadata
    print("\n" + "-" * 80)
    print(f"  Timestamp: {result.get('timestamp', 'N/A')}")
    print(f"  Jira Tickets Retrieved: {len(result.get('jira_metrics', []))}")
    
    tableau_snapshot = result.get("tableau_snapshot")
    if tableau_snapshot:
        print(f"  Tableau Dashboard: {tableau_snapshot.get('dashboard', 'N/A')}")
    
    print("="*80 + "\n")


def run_consistency_check(args: argparse.Namespace) -> int:
    """Execute consistency check workflow.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success)
    """
    runner = WorkflowRunner()
    
    # Build parameters from args
    params = {}
    if args.jql:
        params["jql"] = args.jql
    if args.sql:
        params["sql_query"] = args.sql
    if args.dashboard:
        params["tableau_dashboard"] = args.dashboard
    if args.looker_metrics:
        params["looker_metrics"] = args.looker_metrics.split(",")
    if args.expected_counts:
        try:
            params["expected_status_counts"] = json.loads(args.expected_counts)
        except json.JSONDecodeError as e:
            print(f"Error parsing expected-counts JSON: {e}", file=sys.stderr)
            return 1
    
    # Run workflow
    result = runner.consistency_check_workflow(params)
    
    # Send alerts if requested
    if args.alert:
        alert_config = {
            'slack_webhook_url': config.slack_webhook_url,
            'email_config': {
                'smtp_host': config.smtp_host,
                'smtp_port': config.smtp_port,
                'smtp_user': config.smtp_user,
                'smtp_password': config.smtp_password,
                'from_email': config.email_from,
                'to_emails': config.email_to.split(',') if config.email_to else []
            }
        }
        alerters = create_alerter(args.alert, alert_config)
        if alerters:
            threshold = args.alert_threshold if args.alert_threshold is not None else config.alert_threshold
            for alerter in alerters:
                alerter.send_alert(result, threshold=threshold)
    
    # Export to Excel if requested
    if args.output:
        runner.export_to_excel(result, args.output)
    
    # Output result based on format
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print_pretty_output(result)
    
    return 0


def run_schedule(args: argparse.Namespace) -> int:
    """Execute scheduling workflow.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success)
    """
    scheduler = CheckScheduler(data_dir=args.data_dir)
    
    # Build parameters from args
    params = {}
    if args.jql:
        params["jql"] = args.jql
    if args.sql:
        params["sql_query"] = args.sql
    if args.dashboard:
        params["tableau_dashboard"] = args.dashboard
    if args.looker_metrics:
        params["looker_metrics"] = args.looker_metrics.split(",")
    
    # Run scheduler based on mode
    if args.mode == "interval":
        scheduler.schedule_interval(
            interval_hours=args.interval,
            params=params,
            alert_type=args.alert,
            alert_on_mismatch=args.alert_on_mismatch
        )
    elif args.mode == "cron":
        scheduler.schedule_cron(
            cron_expression=args.cron,
            params=params,
            alert_type=args.alert,
            alert_on_mismatch=args.alert_on_mismatch
        )
    
    return 0


def main() -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AI Analytics Orchestrator - Coordinate MCP servers for analytics validation"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # run_consistency_check command
    consistency_parser = subparsers.add_parser(
        "run_consistency_check",
        help="Run consistency check across all data sources"
    )
    consistency_parser.add_argument(
        "--jql",
        type=str,
        help="JQL query for Jira metrics"
    )
    consistency_parser.add_argument(
        "--sql",
        type=str,
        help="SQL query for database metrics"
    )
    consistency_parser.add_argument(
        "--dashboard",
        type=str,
        default="main",
        help="Tableau dashboard name to capture"
    )
    consistency_parser.add_argument(
        "--looker-metrics",
        type=str,
        help="Comma-separated list of Looker metrics to fetch"
    )
    consistency_parser.add_argument(
        "--expected-counts",
        type=str,
        help='Expected status counts from Tableau as JSON, e.g. \'{"In Progress": 52, "Closed": 100, "TOTAL": 200}\''
    )
    consistency_parser.add_argument(
        "--format",
        type=str,
        choices=["json", "pretty"],
        default="pretty",
        help="Output format: json (raw JSON) or pretty (formatted table)"
    )
    consistency_parser.add_argument(
        "--output",
        type=str,
        help="Export results to Excel file (e.g., report.xlsx)"
    )
    consistency_parser.add_argument(
        "--alert",
        type=str,
        choices=["slack", "email", "both"],
        help="Send alerts if inconsistencies detected (requires configuration)"
    )
    consistency_parser.add_argument(
        "--alert-threshold",
        type=int,
        default=None,
        help="Minimum number of inconsistencies to trigger alert (default: 1)"
    )
    
    # schedule command
    schedule_parser = subparsers.add_parser(
        "schedule",
        help="Schedule automated consistency checks"
    )
    schedule_parser.add_argument(
        "--mode",
        type=str,
        choices=["interval", "cron"],
        default="interval",
        help="Scheduling mode: interval (run in-process) or cron (generate crontab entry)"
    )
    schedule_parser.add_argument(
        "--interval",
        type=int,
        default=6,
        help="Hours between checks (for interval mode)"
    )
    schedule_parser.add_argument(
        "--cron",
        type=str,
        default="0 */6 * * *",
        help="Cron expression (for cron mode, e.g., '0 */6 * * *' for every 6 hours)"
    )
    schedule_parser.add_argument(
        "--jql",
        type=str,
        help="JQL query for Jira metrics"
    )
    schedule_parser.add_argument(
        "--sql",
        type=str,
        help="SQL query for database metrics"
    )
    schedule_parser.add_argument(
        "--dashboard",
        type=str,
        default="main",
        help="Tableau dashboard name to capture"
    )
    schedule_parser.add_argument(
        "--looker-metrics",
        type=str,
        help="Comma-separated list of Looker metrics to fetch"
    )
    schedule_parser.add_argument(
        "--alert",
        type=str,
        choices=["slack", "email", "both"],
        help="Send alerts if inconsistencies detected"
    )
    schedule_parser.add_argument(
        "--alert-on-mismatch",
        action="store_true",
        default=True,
        help="Only send alerts when inconsistencies are found (default: True)"
    )
    schedule_parser.add_argument(
        "--data-dir",
        type=str,
        default="data",
        help="Directory to store check results"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Load configuration
    load_config()
    
    # Route to appropriate command
    if args.command == "run_consistency_check":
        return run_consistency_check(args)
    elif args.command == "schedule":
        return run_schedule(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
