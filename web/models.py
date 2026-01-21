"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class CheckRequest(BaseModel):
    """Request model for running a consistency check."""
    jql: Optional[str] = Field(None, description="JQL query for Jira")
    sql_query: Optional[str] = Field(None, description="SQL query to execute")
    tableau_dashboard: Optional[str] = Field("main", description="Tableau dashboard name")
    looker_metrics: Optional[List[str]] = Field(None, description="List of Looker metrics to fetch")
    expected_status_counts: Optional[Dict[str, int]] = Field(None, description="Expected status counts")


class CheckResponse(BaseModel):
    """Response model for check execution."""
    check_id: int
    status: str
    message: str


class StatusOverview(BaseModel):
    """Response model for status overview."""
    last_check_time: Optional[str]
    total_checks: int
    inconsistencies_count: int
    quality_scores: Dict[str, float]
    sources_checked: List[str]


class CheckSummary(BaseModel):
    """Summary information for a check."""
    id: int
    timestamp: str
    status: str
    sources_checked: str
    inconsistencies_count: int
    jira_count: int
    sql_count: int
    tableau_available: bool
    looker_count: int


class CheckDetails(BaseModel):
    """Detailed check results."""
    id: int
    timestamp: str
    status: str
    sources_checked: str
    inconsistencies_count: int
    jira_metrics: List[Dict[str, Any]]
    sql_metrics: List[Dict[str, Any]]
    tableau_snapshot: Optional[Dict[str, Any]]
    looker_metrics: List[Dict[str, Any]]
    inconsistencies: List[Dict[str, Any]]
