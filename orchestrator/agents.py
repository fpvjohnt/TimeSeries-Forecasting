"""Reasoning and orchestration logic for coordinating MCP calls."""

from typing import List, Dict, Any

from .mcp_clients import JiraMCPClient, SQLMCPClient, TableauMCPClient, LookerMCPClient
from .models import ConsistencyCheckResult


class AnalyticsOrchestrator:
    """Orchestrates calls to multiple MCP servers and reasons over results."""
    
    def __init__(self):
        self.jira_client = JiraMCPClient()
        self.sql_client = SQLMCPClient()
        self.tableau_client = TableauMCPClient()
        self.looker_client = LookerMCPClient()
    
    def run_consistency_check(
        self,
        jql: str = None,
        sql_query: str = None,
        tableau_dashboard: str = "main",
        looker_metrics: List[str] = None,
        expected_status_counts: Dict[str, int] = None
    ) -> ConsistencyCheckResult:
        """Run consistency check across all data sources.
        
        Args:
            jql: Optional JQL query for Jira
            sql_query: Optional SQL query for database
            tableau_dashboard: Name of Tableau dashboard to capture
            looker_metrics: List of metric names to fetch from Looker
            expected_status_counts: Optional dict of expected status counts from Tableau/other source
            
        Returns:
            ConsistencyCheckResult with data from all sources
        """
        # Pull metrics from Jira
        jira_metrics = self.jira_client.get_metrics(jql)
        
        # Calculate status breakdown
        status_breakdown = self._calculate_status_breakdown(jira_metrics)
        
        # Query SQL via remote VM MCP
        sql_metrics = []
        if sql_query:
            sql_metric = self.sql_client.query(sql_query, "custom_query")
            sql_metrics.append(sql_metric)
        
        # Capture Tableau screenshot
        tableau_snapshot = self.tableau_client.capture_screenshot(tableau_dashboard)
        
        # Fetch Looker metric definitions
        looker_metric_defs = self.looker_client.get_metric_definitions(looker_metrics)
        
        # Detect inconsistencies
        inconsistencies = self._detect_inconsistencies(
            status_breakdown, expected_status_counts
        )
        
        result = ConsistencyCheckResult(
            jira_metrics=jira_metrics,
            sql_metrics=sql_metrics,
            tableau_snapshot=tableau_snapshot,
            looker_metrics=looker_metric_defs,
            inconsistencies=inconsistencies
        )
        
        # Add status breakdown to result
        result.status_breakdown = status_breakdown
        
        return result
    
    def _calculate_status_breakdown(self, jira_metrics) -> Dict[str, int]:
        """Calculate count of tickets by status.
        
        Args:
            jira_metrics: List of Jira metrics
            
        Returns:
            Dictionary with status counts
        """
        status_counts = {}
        total_count = 0
        
        for metric in jira_metrics:
            # Skip error metrics
            if metric.issue_key == "ERROR":
                continue
            
            status = metric.metadata.get("issue_status", "Unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
            total_count += 1
        
        # Add total count
        status_counts["TOTAL"] = total_count
        
        return status_counts
    
    def _detect_inconsistencies(
        self,
        jira_status_breakdown: Dict[str, int],
        expected_status_counts: Dict[str, int] = None
    ) -> List[Dict[str, Any]]:
        """Detect inconsistencies between Jira and expected values.
        
        Args:
            jira_status_breakdown: Status counts from Jira
            expected_status_counts: Expected status counts from Tableau/other source
            
        Returns:
            List of inconsistency dictionaries with details
        """
        inconsistencies = []
        
        # If no expected counts provided, no inconsistencies to detect
        if not expected_status_counts:
            return inconsistencies
        
        # Compare each status
        all_statuses = set(jira_status_breakdown.keys()) | set(expected_status_counts.keys())
        
        for status in all_statuses:
            if status == "TOTAL":
                continue  # Skip total for individual status comparison
                
            jira_count = jira_status_breakdown.get(status, 0)
            expected_count = expected_status_counts.get(status, 0)
            
            if jira_count != expected_count:
                difference = jira_count - expected_count
                inconsistencies.append({
                    "status": status,
                    "jira_count": jira_count,
                    "expected_count": expected_count,
                    "difference": difference,
                    "severity": "high" if abs(difference) > 5 else "medium" if abs(difference) > 2 else "low",
                    "message": f"Status '{status}': Jira shows {jira_count}, expected {expected_count} (diff: {difference:+d})"
                })
        
        # Compare totals
        jira_total = jira_status_breakdown.get("TOTAL", 0)
        expected_total = expected_status_counts.get("TOTAL", 0)
        
        if jira_total != expected_total:
            difference = jira_total - expected_total
            inconsistencies.append({
                "status": "TOTAL",
                "jira_count": jira_total,
                "expected_count": expected_total,
                "difference": difference,
                "severity": "critical" if abs(difference) > 10 else "high",
                "message": f"Total tickets: Jira shows {jira_total}, expected {expected_total} (diff: {difference:+d})"
            })
        
        return inconsistencies
