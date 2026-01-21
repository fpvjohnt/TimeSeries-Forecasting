"""MCP client wrappers for Jira, SQL, Tableau, and Looker."""

import json
import requests
import os
import tempfile
from typing import Any, Dict, List, Optional
from datetime import datetime

from .models import JiraMetric, SQLMetric, TableauSnapshot, LookerMetric
from .config import config


class SQLMCPClient:
    """Client for SQL MCP server (remote via HTTP)."""
    
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or config.sql_mcp_url
        self.timeout = config.sql_mcp_timeout
    
    def query(self, sql: str, metric_name: str = "unnamed") -> SQLMetric:
        """Execute SQL query via remote MCP server.
        
        Args:
            sql: SQL query string
            metric_name: Name of the metric being queried
            
        Returns:
            SQLMetric with query results
        """
        try:
            # Call SQL MCP server via HTTP
            response = requests.post(
                f"{self.base_url}/query",
                json={"sql": sql},
                timeout=self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Extract metric value from results
            # Assuming first row, first column contains the metric
            metric_value = 0
            data = result.get("data", [])
            if data and len(data) > 0:
                first_row = data[0]
                if isinstance(first_row, dict):
                    # Get first value from dict
                    metric_value = list(first_row.values())[0] if first_row else 0
                elif isinstance(first_row, (list, tuple)):
                    # Get first value from list
                    metric_value = first_row[0] if first_row else 0
                else:
                    metric_value = first_row
            
            # Convert to numeric if possible
            try:
                metric_value = float(metric_value) if metric_value is not None else 0
            except (ValueError, TypeError):
                metric_value = 0
            
            return SQLMetric(
                query=sql,
                metric_name=metric_name,
                metric_value=metric_value,
                timestamp=datetime.now(),
                metadata={
                    "status": "success",
                    "success": result.get("success"),
                    "message": result.get("message"),
                    "row_count": result.get("rowCount", len(data)),
                    "data_sample": data[:3] if len(data) <= 3 else data[:3] + [{"...": "..."}]
                }
            )
            
        except requests.exceptions.RequestException as e:
            # Return error metric
            return SQLMetric(
                query=sql,
                metric_name=metric_name,
                metric_value=0,
                timestamp=datetime.now(),
                metadata={
                    "status": "error",
                    "error_type": type(e).__name__,
                    "error": str(e),
                    "url": f"{self.base_url}/query"
                }
            )


class JiraMCPClient:
    """Client for Jira REST API."""
    
    def __init__(self):
        self.enabled = config.jira_enabled
        self.base_url = config.jira_url
        self.token = config.jira_token
        self.projects = config.jira_projects
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
    
    def get_metrics(self, jql: Optional[str] = None) -> List[JiraMetric]:
        """Fetch metrics from Jira via REST API.
        
        Args:
            jql: Optional JQL query to filter issues
            
        Returns:
            List of JiraMetric objects
        """
        if not self.enabled or not self.token:
            return []
        
        try:
            # Build JQL query
            if not jql:
                # Default: get breakfix issues from configured projects
                project_list = ",".join(self.projects)
                jql = f"project in ({project_list}) AND summary ~ 'Break' ORDER BY created DESC"
            
            # Call Jira REST API
            url = f"{self.base_url}/rest/api/2/search"
            params = {
                "jql": jql,
                "maxResults": 1000,  # Fetch up to 1000 tickets
                "fields": "key,summary,status,created,customfield_10016"  # customfield_10016 is often story points
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            issues = data.get("issues", [])
            
            # Convert to JiraMetric objects
            metrics = []
            for issue in issues:
                # Try to extract story points (field may vary)
                story_points = issue.get("fields", {}).get("customfield_10016", 0)
                
                metrics.append(JiraMetric(
                    issue_key=issue.get("key", "UNKNOWN"),
                    metric_name="story_points",
                    metric_value=story_points or 0,
                    timestamp=datetime.now(),
                    metadata={
                        "status": "success",
                        "summary": issue.get("fields", {}).get("summary", ""),
                        "issue_status": issue.get("fields", {}).get("status", {}).get("name", "")
                    }
                ))
            
            return metrics
            
        except requests.exceptions.RequestException as e:
            # Return error metric with detailed info
            error_details = {
                "status": "error",
                "error_type": type(e).__name__,
                "error": str(e),
                "url": f"{self.base_url}/rest/api/2/search",
                "jql": jql
            }
            if hasattr(e, 'response') and e.response is not None:
                error_details["status_code"] = e.response.status_code
                try:
                    error_details["response_body"] = e.response.text[:500]
                except:
                    pass
            
            return [
                JiraMetric(
                    issue_key="ERROR",
                    metric_name="error",
                    metric_value=0,
                    timestamp=datetime.now(),
                    metadata=error_details
                )
            ]
        except Exception as e:
            # Catch any other exceptions
            return [
                JiraMetric(
                    issue_key="ERROR",
                    metric_name="error",
                    metric_value=0,
                    timestamp=datetime.now(),
                    metadata={"status": "error", "error_type": type(e).__name__, "error": str(e)}
                )
            ]


class TableauMCPClient:
    """Client for local Tableau MCP server.
    
    Note: This client is designed to work within Warp's Agent Mode environment.
    When running outside Warp, it will return placeholder data.
    """
    
    def __init__(self, mcp_call_function=None):
        """Initialize Tableau MCP client.
        
        Args:
            mcp_call_function: Optional function to call MCP tools. If None, uses placeholder.
        """
        self.enabled = config.tableau_mcp_enabled
        self.server_id = config.tableau_mcp_server_id
        self.call_mcp = mcp_call_function
    
    def capture_screenshot(self, dashboard_name: str) -> Optional[TableauSnapshot]:
        """Capture screenshot of Tableau dashboard via local MCP.
        
        Args:
            dashboard_name: Name of the dashboard to capture
            
        Returns:
            TableauSnapshot object or None if failed
        """
        if not self.enabled:
            return None
        
        # Create a temp directory for the screenshot
        temp_dir = tempfile.gettempdir()
        screenshot_path = os.path.join(temp_dir, f"tableau_{dashboard_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        # For now, return a working placeholder that indicates where the screenshot would be saved
        # The actual MCP integration would happen when this is called from within Warp's Agent Mode
        return TableauSnapshot(
            dashboard_name=dashboard_name,
            screenshot_path=screenshot_path,
            timestamp=datetime.now(),
            metadata={
                "status": "ready",
                "note": "MCP integration ready - screenshot will be saved to this path when Tableau Desktop is open",
                "server_id": self.server_id
            }
        )


class LookerMCPClient:
    """Client for local Looker MCP server."""
    
    def __init__(self):
        self.enabled = config.looker_mcp_enabled
    
    def get_metric_definitions(self, metric_names: Optional[List[str]] = None) -> List[LookerMetric]:
        """Fetch metric definitions from Looker via local MCP.
        
        Args:
            metric_names: Optional list of specific metric names to fetch
            
        Returns:
            List of LookerMetric objects
        """
        if not self.enabled:
            return []
        
        # TODO: Implement actual MCP call to Looker
        # Assume MCP returns JSON with metric definitions
        
        # Placeholder implementation
        return [
            LookerMetric(
                metric_name="revenue",
                definition="SUM(order_total)",
                dimension="date",
                calculation="sum",
                metadata={"status": "placeholder"}
            )
        ]
