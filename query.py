#!/usr/bin/env python3
"""Simple CLI for querying SQL and Jira with plain text output."""

import sys
import argparse
from orchestrator.mcp_clients import SQLMCPClient, JiraMCPClient


def sql_query(query: str):
    """Execute SQL query and print results in plain text."""
    client = SQLMCPClient()
    result = client.query(query, 'query_result')
    
    if result.metadata.get('status') == 'error':
        print(f"❌ Error: {result.metadata.get('error')}")
        return
    
    print(f"Result: {result.metric_value}")
    print(f"Rows returned: {result.metadata.get('row_count')}")
    
    # Print data if available
    data = result.metadata.get('data_sample', [])
    if data:
        print("\nData:")
        for row in data:
            if isinstance(row, dict):
                for key, value in row.items():
                    print(f"  {key}: {value}")
                print()


def jira_query(jql: str):
    """Execute Jira query and print results in plain text."""
    client = JiraMCPClient()
    metrics = client.get_metrics(jql)
    
    if metrics and metrics[0].metadata.get('status') == 'error':
        print(f"❌ Error: {metrics[0].metadata.get('error')}")
        return
    
    print(f"Total issues found: {len(metrics)}")
    print()
    
    for metric in metrics[:10]:  # Show first 10
        print(f"{metric.issue_key}: {metric.metadata.get('summary', 'N/A')}")
        print(f"  Status: {metric.metadata.get('issue_status', 'N/A')}")
        print(f"  Story Points: {metric.metric_value}")
        print()
    
    if len(metrics) > 10:
        print(f"... and {len(metrics) - 10} more issues")


def main():
    parser = argparse.ArgumentParser(
        description='Query SQL or Jira with plain text output',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # SQL query
  python query.py sql "SELECT COUNT(*) as count FROM tickets WHERE status='Open'"
  
  # Jira query
  python query.py jira "project = APT AND status = Open"
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # SQL command
    sql_parser = subparsers.add_parser('sql', help='Execute SQL query')
    sql_parser.add_argument('query', help='SQL query to execute')
    
    # Jira command
    jira_parser = subparsers.add_parser('jira', help='Execute Jira JQL query')
    jira_parser.add_argument('jql', help='JQL query to execute')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == 'sql':
        sql_query(args.query)
    elif args.command == 'jira':
        jira_query(args.jql)


if __name__ == '__main__':
    main()
