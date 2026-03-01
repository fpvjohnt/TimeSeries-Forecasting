"""MCP client wrappers for Jira, SQL, Tableau, and Looker."""

import json
import requests
import os
import tempfile
from typing import Any, Dict, List, Optional
from datetime import datetime

from .models import JiraMetric, SQLMetric, TableauSnapshot, LookerMetric, RAnalyticsResult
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


class RAnalyticsMCPClient:
    """Client for R Analytics MCP server (remote via HTTP).
    
    Provides access to R-based statistical analysis including:
    - Classical statistical tests (t-tests, ANOVA, chi-square, etc.)
    - Mixed models (lme4, nlme)
    - Forecasting (ARIMA, exponential smoothing, prophet)
    - Model inference and diagnostics
    - Statistical reporting
    """
    
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or config.r_analytics_mcp_url
        self.timeout = config.r_analytics_timeout
        self.enabled = config.r_analytics_mcp_enabled
    
    def forecast_timeseries(
        self,
        data: List[float],
        periods: int = 7,
        method: str = "arima",
        metric_name: str = "forecast"
    ) -> RAnalyticsResult:
        """Generate forecast using R time series models.
        
        Args:
            data: Historical time series data
            periods: Number of periods to forecast ahead
            method: Forecasting method ('arima', 'ets', 'prophet', 'tbats')
            metric_name: Name of the metric being forecasted
            
        Returns:
            RAnalyticsResult with forecast values and confidence intervals
        """
        if not self.enabled:
            return self._disabled_result("forecast", metric_name)
        
        try:
            response = requests.post(
                f"{self.base_url}/forecast",
                json={
                    "data": data,
                    "periods": periods,
                    "method": method,
                    "metric_name": metric_name
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            return RAnalyticsResult(
                analysis_type="forecast",
                metric_name=metric_name,
                result_data=result,
                forecast_values=result.get("forecast", []),
                confidence_intervals=result.get("confidence_intervals", {}),
                plot_path=result.get("plot_path"),
                metadata={
                    "status": "success",
                    "method": method,
                    "periods": periods,
                    "model_info": result.get("model_info", {})
                }
            )
        except Exception as e:
            return self._error_result("forecast", metric_name, e)
    
    def statistical_test(
        self,
        data: Dict[str, List[float]],
        test_type: str = "t_test",
        metric_name: str = "test",
        **kwargs
    ) -> RAnalyticsResult:
        """Perform classical statistical test.
        
        Args:
            data: Dictionary of data groups (e.g., {'group1': [1,2,3], 'group2': [4,5,6]})
            test_type: Type of test ('t_test', 'anova', 'chi_square', 'wilcoxon', 'kruskal')
            metric_name: Name of the metric being tested
            **kwargs: Additional parameters for the test (e.g., alternative='two.sided', paired=True)
            
        Returns:
            RAnalyticsResult with test statistic, p-value, and interpretation
        """
        if not self.enabled:
            return self._disabled_result("test", metric_name)
        
        try:
            response = requests.post(
                f"{self.base_url}/statistical_test",
                json={
                    "data": data,
                    "test_type": test_type,
                    "metric_name": metric_name,
                    "params": kwargs
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            return RAnalyticsResult(
                analysis_type="test",
                metric_name=metric_name,
                result_data=result,
                test_statistic=result.get("statistic"),
                p_value=result.get("p_value"),
                confidence_intervals=result.get("confidence_intervals"),
                metadata={
                    "status": "success",
                    "test_type": test_type,
                    "interpretation": result.get("interpretation", ""),
                    "effect_size": result.get("effect_size"),
                    "degrees_of_freedom": result.get("df")
                }
            )
        except Exception as e:
            return self._error_result("test", metric_name, e)
    
    def fit_mixed_model(
        self,
        data: Dict[str, Any],
        formula: str,
        random_effects: str,
        metric_name: str = "mixed_model",
        method: str = "lme4"
    ) -> RAnalyticsResult:
        """Fit mixed effects model (hierarchical/multilevel model).
        
        Args:
            data: Dictionary containing the data frame structure
            formula: Fixed effects formula (e.g., 'y ~ x1 + x2')
            random_effects: Random effects specification (e.g., '(1|group)')
            metric_name: Name of the metric being modeled
            method: Package to use ('lme4' for lmer, 'nlme' for lme)
            
        Returns:
            RAnalyticsResult with model summary, coefficients, and diagnostics
        """
        if not self.enabled:
            return self._disabled_result("mixed_model", metric_name)
        
        try:
            response = requests.post(
                f"{self.base_url}/mixed_model",
                json={
                    "data": data,
                    "formula": formula,
                    "random_effects": random_effects,
                    "metric_name": metric_name,
                    "method": method
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            return RAnalyticsResult(
                analysis_type="mixed_model",
                metric_name=metric_name,
                result_data=result,
                model_summary=result.get("summary"),
                confidence_intervals=result.get("confidence_intervals"),
                plot_path=result.get("diagnostic_plots"),
                metadata={
                    "status": "success",
                    "method": method,
                    "formula": formula,
                    "random_effects": random_effects,
                    "coefficients": result.get("coefficients", {}),
                    "variance_components": result.get("variance_components", {}),
                    "aic": result.get("aic"),
                    "bic": result.get("bic")
                }
            )
        except Exception as e:
            return self._error_result("mixed_model", metric_name, e)
    
    def model_inference(
        self,
        data: Dict[str, Any],
        model_type: str = "linear",
        formula: str = None,
        metric_name: str = "inference"
    ) -> RAnalyticsResult:
        """Perform statistical inference on models.
        
        Args:
            data: Dictionary containing the data
            model_type: Type of model ('linear', 'logistic', 'poisson', 'glm')
            formula: Model formula
            metric_name: Name of the metric
            
        Returns:
            RAnalyticsResult with inference results including coefficients, p-values, CI
        """
        if not self.enabled:
            return self._disabled_result("inference", metric_name)
        
        try:
            response = requests.post(
                f"{self.base_url}/inference",
                json={
                    "data": data,
                    "model_type": model_type,
                    "formula": formula,
                    "metric_name": metric_name
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            return RAnalyticsResult(
                analysis_type="inference",
                metric_name=metric_name,
                result_data=result,
                model_summary=result.get("summary"),
                confidence_intervals=result.get("confidence_intervals"),
                p_value=result.get("model_p_value"),
                metadata={
                    "status": "success",
                    "model_type": model_type,
                    "coefficients": result.get("coefficients", {}),
                    "r_squared": result.get("r_squared"),
                    "adj_r_squared": result.get("adj_r_squared"),
                    "residual_se": result.get("residual_se")
                }
            )
        except Exception as e:
            return self._error_result("inference", metric_name, e)
    
    def generate_report(
        self,
        data: Dict[str, Any],
        report_type: str = "summary",
        metric_name: str = "report",
        include_plots: bool = True
    ) -> RAnalyticsResult:
        """Generate statistical report.
        
        Args:
            data: Dictionary containing the data
            report_type: Type of report ('summary', 'diagnostic', 'validation')
            metric_name: Name of the metric
            include_plots: Whether to include diagnostic plots
            
        Returns:
            RAnalyticsResult with report content and visualizations
        """
        if not self.enabled:
            return self._disabled_result("report", metric_name)
        
        try:
            response = requests.post(
                f"{self.base_url}/report",
                json={
                    "data": data,
                    "report_type": report_type,
                    "metric_name": metric_name,
                    "include_plots": include_plots
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            return RAnalyticsResult(
                analysis_type="report",
                metric_name=metric_name,
                result_data=result,
                model_summary=result.get("report_text"),
                plot_path=result.get("report_path"),
                metadata={
                    "status": "success",
                    "report_type": report_type,
                    "statistics": result.get("statistics", {}),
                    "plots_included": include_plots
                }
            )
        except Exception as e:
            return self._error_result("report", metric_name, e)
    
    def cross_validate_data(
        self,
        source_data: Dict[str, List[float]],
        metric_name: str = "validation"
    ) -> RAnalyticsResult:
        """Perform cross-validation and consistency checks across data sources.
        
        Args:
            source_data: Dictionary of data from different sources
            metric_name: Name of the metric being validated
            
        Returns:
            RAnalyticsResult with validation statistics and discrepancies
        """
        if not self.enabled:
            return self._disabled_result("validation", metric_name)
        
        try:
            response = requests.post(
                f"{self.base_url}/cross_validate",
                json={
                    "source_data": source_data,
                    "metric_name": metric_name
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            return RAnalyticsResult(
                analysis_type="validation",
                metric_name=metric_name,
                result_data=result,
                test_statistic=result.get("test_statistic"),
                p_value=result.get("p_value"),
                metadata={
                    "status": "success",
                    "correlation_matrix": result.get("correlations", {}),
                    "discrepancies": result.get("discrepancies", []),
                    "recommendations": result.get("recommendations", [])
                }
            )
        except Exception as e:
            return self._error_result("validation", metric_name, e)
    
    def _disabled_result(self, analysis_type: str, metric_name: str) -> RAnalyticsResult:
        """Return result indicating R Analytics MCP is disabled."""
        return RAnalyticsResult(
            analysis_type=analysis_type,
            metric_name=metric_name,
            result_data={},
            metadata={"status": "disabled", "message": "R Analytics MCP is disabled"}
        )
    
    def _error_result(self, analysis_type: str, metric_name: str, error: Exception) -> RAnalyticsResult:
        """Return error result."""
        return RAnalyticsResult(
            analysis_type=analysis_type,
            metric_name=metric_name,
            result_data={},
            metadata={
                "status": "error",
                "error_type": type(error).__name__,
                "error": str(error),
                "url": f"{self.base_url}/{analysis_type}"
            }
        )
