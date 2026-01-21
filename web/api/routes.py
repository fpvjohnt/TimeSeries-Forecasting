"""API routes for web dashboard."""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List
import json

from web.models import (
    CheckRequest, CheckResponse, StatusOverview,
    CheckSummary, CheckDetails
)
from web.database import Database
from orchestrator.workflows import WorkflowRunner
from orchestrator.nl_query import NaturalLanguageQueryProcessor
from orchestrator.mcp_clients import JiraMCPClient

router = APIRouter(prefix="/api", tags=["checks"])
db = Database()


@router.get("/status", response_model=StatusOverview)
async def get_status():
    """Get current status overview."""
    try:
        overview = db.get_status_overview()
        latest = overview.get("latest_check")
        
        if not latest:
            return StatusOverview(
                last_check_time=None,
                total_checks=0,
                inconsistencies_count=0,
                quality_scores={},
                sources_checked=[]
            )
        
        sources = json.loads(latest.get("sources_checked", "[]"))
        
        return StatusOverview(
            last_check_time=latest.get("timestamp"),
            total_checks=overview.get("summary", {}).get("total_checks", 0),
            inconsistencies_count=latest.get("inconsistencies_count", 0),
            quality_scores=overview.get("quality_scores", {}),
            sources_checked=sources
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/checks/run", response_model=CheckResponse)
async def run_check(request: CheckRequest, background_tasks: BackgroundTasks):
    """Run a consistency check."""
    try:
        # Build parameters
        params = {}
        if request.jql:
            params["jql"] = request.jql
        if request.sql_query:
            params["sql_query"] = request.sql_query
        if request.tableau_dashboard:
            params["tableau_dashboard"] = request.tableau_dashboard
        if request.looker_metrics:
            params["looker_metrics"] = request.looker_metrics
        if request.expected_status_counts:
            params["expected_status_counts"] = request.expected_status_counts
        
        # Run check
        runner = WorkflowRunner()
        result = runner.consistency_check_workflow(params)
        
        # Save to database
        check_id = db.save_check_result(result)
        
        return CheckResponse(
            check_id=check_id,
            status="completed",
            message=f"Check completed with {len(result.get('inconsistencies', []))} inconsistencies"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/checks/history", response_model=List[CheckSummary])
async def get_check_history(limit: int = 50):
    """Get check history."""
    try:
        checks = db.get_check_history(limit=limit)
        return [CheckSummary(**check) for check in checks]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/checks/{check_id}", response_model=CheckDetails)
async def get_check_details(check_id: int):
    """Get detailed results for a specific check."""
    try:
        check = db.get_check_details(check_id)
        if not check:
            raise HTTPException(status_code=404, detail="Check not found")
        return CheckDetails(**check)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jira/projects")
async def get_jira_projects():
    """Get available Jira projects."""
    try:
        # Return available projects (can be extended to query Jira API)
        projects = [
            {"key": "APT", "name": "AP Technology"},
            {"key": "ENG", "name": "Engineering"},
            {"key": "OPS", "name": "Operations"}
        ]
        return {"projects": projects}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jira/epics")
async def get_jira_epics(project: str = "APT"):
    """Get available epics for a project."""
    try:
        # Return available epics (can be extended to query Jira API)
        epics = [
            {"key": "APT-1132", "name": "Break/Fix", "summary": "Break/Fix Epic"},
            {"key": "APT-FEATURE", "name": "Features", "summary": "New Features"},
            {"key": "APT-TECH-DEBT", "name": "Tech Debt", "summary": "Technical Debt"}
        ]
        return {"project": project, "epics": epics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/jira/tickets")
async def get_jira_tickets(project: str = "APT", epic: str = None, status: str = "active"):
    """Get tickets for a project and optionally filter by epic."""
    try:
        # Build JQL
        jql_parts = [f"project = {project}"]
        
        if epic:
            jql_parts.append(f"\"Epic Link\" = {epic}")
        
        if status == "active":
            jql_parts.append("status IN ('Open', 'In Progress', 'To Do')")
        
        jql = " AND ".join(jql_parts)
        
        # Query Jira
        jira_client = JiraMCPClient()
        metrics = jira_client.get_metrics(jql)
        
        # Count by status
        status_counts = {}
        tickets = []
        
        for metric in metrics:
            ticket_status = metric.metadata.get("issue_status", "Unknown")
            status_counts[ticket_status] = status_counts.get(ticket_status, 0) + 1
            
            tickets.append({
                "key": metric.issue_key,
                "summary": metric.metadata.get("summary", ""),
                "status": ticket_status
            })
        
        return {
            "project": project,
            "epic": epic,
            "status_filter": status,
            "total_tickets": len(tickets),
            "status_breakdown": status_counts,
            "tickets": tickets[:50]  # Limit to 50 for display
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sql/parse-nl")
async def parse_natural_language_query(query: dict):
    """Parse natural language query and execute it against SQL Server."""
    try:
        nl_query = query.get("query", "")
        if not nl_query:
            raise HTTPException(status_code=400, detail="Query is required")
        
        processor = NaturalLanguageQueryProcessor()
        result = processor.parse_query(nl_query)
        
        # Try to execute the query against SQL MCP server (optional)
        try:
            from orchestrator.mcp_clients import SQLMCPClient
            sql_client = SQLMCPClient()
            
            sql_result = sql_client.query(result["sql"], metric_name="nl_query")
            
            # Add execution results to response
            result["execution_result"] = {
                "metric_value": sql_result.metric_value,
                "status": sql_result.metadata.get("status"),
                "row_count": sql_result.metadata.get("row_count", 0),
                "data_sample": sql_result.metadata.get("data_sample", []),
                "error": sql_result.metadata.get("error") if sql_result.metadata.get("status") == "error" else None
            }
        except Exception as exec_error:
            # If execution fails, still return the parsed query
            result["execution_result"] = {
                "status": "not_executed",
                "message": "SQL generated successfully. Connect SQL MCP server to execute.",
                "error": str(exec_error)
            }
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/looker/metrics")
async def get_looker_metrics():
    """Get available Looker metrics."""
    try:
        # Return available metrics (can be extended to query Looker API)
        metrics = [
            {"name": "revenue", "description": "Total Revenue", "type": "sum"},
            {"name": "users", "description": "Active Users", "type": "count_distinct"},
            {"name": "conversion_rate", "description": "Conversion Rate", "type": "percentage"},
            {"name": "ticket_volume", "description": "Ticket Volume", "type": "count"},
            {"name": "resolution_time", "description": "Average Resolution Time", "type": "average"}
        ]
        return {"metrics": metrics}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tableau/dashboards")
async def get_tableau_dashboards():
    """Get available Tableau dashboards."""
    try:
        # Return available dashboards
        dashboards = [
            {"name": "main", "title": "Main Analytics Dashboard"},
            {"name": "apt_breakfix", "title": "APT Breakfix Dashboard"},
            {"name": "monthly_trends", "title": "Monthly Trends"},
            {"name": "quality_metrics", "title": "Data Quality Metrics"}
        ]
        return {"dashboards": dashboards}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
