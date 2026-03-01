"""Shared data models and schemas."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime


@dataclass
class JiraMetric:
    """Represents a metric pulled from Jira."""
    issue_key: str
    metric_name: str
    metric_value: Any
    timestamp: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SQLMetric:
    """Represents a metric queried from SQL database."""
    query: str
    metric_name: str
    metric_value: Any
    timestamp: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TableauSnapshot:
    """Represents a Tableau dashboard screenshot."""
    dashboard_name: str
    screenshot_path: str
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LookerMetric:
    """Represents a Looker metric definition."""
    metric_name: str
    definition: str
    dimension: Optional[str] = None
    calculation: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RAnalyticsResult:
    """Represents result from R Analytics MCP server."""
    analysis_type: str  # 'forecast', 'test', 'mixed_model', 'inference', 'report'
    metric_name: str
    result_data: Dict[str, Any]  # Flexible structure for different analysis types
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Type-specific fields (optional based on analysis_type)
    forecast_values: Optional[List[float]] = None
    test_statistic: Optional[float] = None
    p_value: Optional[float] = None
    confidence_intervals: Optional[Dict[str, tuple]] = None
    model_summary: Optional[str] = None
    plot_path: Optional[str] = None


@dataclass
class ConsistencyCheckResult:
    """Result of a consistency check across data sources."""
    jira_metrics: List[JiraMetric]
    sql_metrics: List[SQLMetric]
    tableau_snapshot: Optional[TableauSnapshot]
    looker_metrics: List[LookerMetric]
    r_analytics_results: List[RAnalyticsResult] = field(default_factory=list)
    inconsistencies: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    status_breakdown: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary for output."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "jira_metrics": [
                {"key": m.issue_key, "name": m.metric_name, "value": m.metric_value, "metadata": m.metadata}
                for m in self.jira_metrics
            ],
            "status_breakdown": self.status_breakdown,
            "sql_metrics": [
                {"name": m.metric_name, "value": m.metric_value}
                for m in self.sql_metrics
            ],
            "tableau_snapshot": {
                "dashboard": self.tableau_snapshot.dashboard_name,
                "path": self.tableau_snapshot.screenshot_path
            } if self.tableau_snapshot else None,
            "looker_metrics": [
                {"name": m.metric_name, "definition": m.definition}
                for m in self.looker_metrics
            ],
            "r_analytics_results": [
                {
                    "analysis_type": r.analysis_type,
                    "metric_name": r.metric_name,
                    "result_data": r.result_data,
                    "timestamp": r.timestamp.isoformat(),
                    "metadata": r.metadata
                }
                for r in self.r_analytics_results
            ],
            "inconsistencies": self.inconsistencies
        }
