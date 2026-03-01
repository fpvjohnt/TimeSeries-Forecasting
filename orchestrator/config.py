"""Configuration for MCP endpoints and application settings."""

import os
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class MCPConfig:
    """Configuration for MCP server endpoints."""
    
    # SQL MCP (remote via HTTP on VM) - ServiceNow database
    sql_mcp_url: str = os.getenv("SQL_MCP_URL", "http://10.16.15.179:8787")
    servicenow_db_host: str = os.getenv("SERVICENOW_DB_HOST", "sndm.nordstrom.net")
    sql_mcp_timeout: int = 30
    
    # Jira REST API (not an MCP server)
    jira_url: str = os.getenv("JIRA_URL", "https://jira.nordstrom.com")
    jira_token: str = os.getenv("JIRA_TOKEN", "")
    jira_enabled: bool = True
    
    def __post_init__(self):
        """Parse jira_projects after initialization."""
        self.jira_projects = os.getenv("JIRA_PROJECTS", "APT").split(",")
    
    # Local MCPs
    tableau_mcp_enabled: bool = True
    looker_mcp_enabled: bool = True
    r_analytics_mcp_enabled: bool = True
    
    # MCP Server IDs (for Warp integration)
    tableau_mcp_server_id: str = "2c8fd075-5405-437f-b3a3-f46edc0bcbfe"
    tableau_server_mcp_id: str = "2d125c57-ddd1-4456-8481-96743b602a1b"
    r_analytics_mcp_server_id: str = os.getenv("R_ANALYTICS_MCP_SERVER_ID", "r-analytics-mcp")
    
    # R Analytics MCP settings
    r_analytics_mcp_url: str = os.getenv("R_ANALYTICS_MCP_URL", "http://localhost:8888")
    r_analytics_timeout: int = 60  # R analyses can take longer
    
    # Application settings
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    output_format: str = "json"  # json or text
    
    # Alerting settings
    slack_webhook_url: str = os.getenv("SLACK_WEBHOOK_URL", "")
    alert_threshold: int = int(os.getenv("ALERT_THRESHOLD", "1"))  # Min inconsistencies to alert
    
    # Email settings
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    email_from: str = os.getenv("EMAIL_FROM", "")
    email_to: str = os.getenv("EMAIL_TO", "")  # Comma-separated list


# Global configuration instance
config = MCPConfig()


def load_config(config_path: Optional[str] = None) -> MCPConfig:
    """Load configuration from file or environment variables.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        MCPConfig instance
    """
    # TODO: Implement loading from config file if provided
    return config
