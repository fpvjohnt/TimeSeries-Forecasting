# AI Analytics Orchestrator - Usage Guide

## Overview
The AI Analytics Orchestrator coordinates multiple data sources (SQL, Jira, Tableau, Looker) to perform analytics validation and consistency checking.

---

## Table of Contents
- [Quick Start](#quick-start)
- [CLI Commands](#cli-commands)
- [Python API](#python-api)
- [MCP Clients](#mcp-clients)
- [Configuration](#configuration)
- [Examples](#examples)

---

## Quick Start

### Installation
```bash
pip install -r requirements.txt
```

### Basic Usage
```bash
# Run a consistency check across all data sources
python -m orchestrator.main run_consistency_check \
  --jql "project = ANALYTICS" \
  --sql "SELECT COUNT(*) as total FROM metrics" \
  --dashboard "analytics_overview" \
  --looker-metrics "revenue,users"
```

---

## CLI Commands

### 1. `run_consistency_check`
Validates data consistency across Jira, SQL, Tableau, and Looker.

**Syntax:**
```bash
python -m orchestrator.main run_consistency_check [OPTIONS]
```

**Options:**
- `--jql TEXT` - JQL query for Jira issues (default: searches for "Break" issues)
- `--sql TEXT` - SQL query to execute on remote database
- `--dashboard TEXT` - Tableau dashboard name to capture
- `--looker-metrics TEXT` - Comma-separated list of Looker metrics

**Examples:**
```bash
# Minimal usage (uses defaults)
python -m orchestrator.main run_consistency_check

# With specific Jira query
python -m orchestrator.main run_consistency_check \
  --jql "project = APT AND created >= -30d"

# With SQL query
python -m orchestrator.main run_consistency_check \
  --sql "SELECT COUNT(*) as count FROM incidents WHERE status='open'"

# Full example with all sources
python -m orchestrator.main run_consistency_check \
  --jql "project = APT AND type = Bug" \
  --sql "SELECT COUNT(*) as bugs FROM jira_sync WHERE type='Bug'" \
  --dashboard "bug_tracking" \
  --looker-metrics "bug_count,resolved_bugs"
```

**Output:**
Returns JSON with:
- `jira_metrics`: List of Jira issue data
- `sql_metrics`: SQL query results
- `tableau_snapshot`: Dashboard screenshot info
- `looker_metrics`: Looker metric values
- `inconsistencies`: Detected data mismatches
- `timestamp`: When check was performed

---

## Python API

### Using MCP Clients Directly

#### SQL MCP Client
```python
from orchestrator.mcp_clients import SQLMCPClient

# Initialize client (uses configured endpoint)
client = SQLMCPClient()

# Execute query
result = client.query('SELECT * FROM users LIMIT 10', 'user_count')

# Access results
print(f'Metric: {result.metric_name}')
print(f'Value: {result.metric_value}')
print(f'Rows: {result.metadata["row_count"]}')
print(f'Data: {result.metadata["data_sample"]}')
```

**Methods:**
- `query(sql: str, metric_name: str) -> SQLMetric`
  - Executes SQL query via remote MCP server
  - Returns first column of first row as metric value
  - Full data available in metadata

#### Jira MCP Client
```python
from orchestrator.mcp_clients import JiraMCPClient

client = JiraMCPClient()

# Get metrics with default JQL
metrics = client.get_metrics()

# Get metrics with custom JQL
metrics = client.get_metrics(jql="project = APT AND status = Open")

# Process results
for metric in metrics:
    print(f'Issue: {metric.issue_key}')
    print(f'Value: {metric.metric_value}')
    print(f'Status: {metric.metadata["issue_status"]}')
```

**Methods:**
- `get_metrics(jql: Optional[str] = None) -> List[JiraMetric]`
  - Fetches Jira issues matching JQL
  - Returns list of metrics (typically story points)
  - Handles authentication via config

#### Tableau MCP Client
```python
from orchestrator.mcp_clients import TableauMCPClient

client = TableauMCPClient()

# Capture dashboard screenshot
snapshot = client.capture_screenshot('sales_dashboard')

print(f'Dashboard: {snapshot.dashboard_name}')
print(f'Screenshot saved to: {snapshot.screenshot_path}')
print(f'Timestamp: {snapshot.timestamp}')
```

**Methods:**
- `capture_screenshot(dashboard_name: str) -> Optional[TableauSnapshot]`
  - Captures screenshot of Tableau dashboard
  - Requires Tableau Desktop MCP integration in Warp
  - Returns path to saved screenshot

#### Looker MCP Client
```python
from orchestrator.mcp_clients import LookerMCPClient

client = LookerMCPClient()

# Get specific metrics
metrics = client.get_metrics(['revenue', 'users', 'conversion_rate'])

for metric in metrics:
    print(f'{metric.metric_name}: {metric.metric_value}')
```

**Methods:**
- `get_metrics(metric_names: List[str]) -> List[LookerMetric]`
  - Fetches specified metrics from Looker
  - Requires Looker MCP integration in Warp

### Using the Orchestrator

```python
from orchestrator.agents import AnalyticsOrchestrator

# Initialize orchestrator
orchestrator = AnalyticsOrchestrator()

# Run consistency check
result = orchestrator.run_consistency_check(
    jql="project = APT",
    sql="SELECT COUNT(*) FROM issues",
    dashboard_name="analytics_dashboard",
    looker_metrics=["total_issues", "open_issues"]
)

# Access results
print(f'Jira metrics: {len(result.jira_metrics)}')
print(f'SQL result: {result.sql_metrics[0].metric_value}')
print(f'Inconsistencies found: {len(result.inconsistencies)}')

for inconsistency in result.inconsistencies:
    print(f'- {inconsistency}')
```

### Using Workflows

```python
from orchestrator.workflows import WorkflowRunner

runner = WorkflowRunner()

# Run predefined workflow
result = runner.consistency_check_workflow(
    jql="project = APT AND created >= -7d",
    sql="SELECT COUNT(*) as weekly_issues FROM issues WHERE created >= DATE_SUB(NOW(), INTERVAL 7 DAY)",
    dashboard_name="weekly_dashboard",
    looker_metrics=["weekly_revenue", "weekly_users"]
)

# Result is a dictionary
print(result['timestamp'])
print(result['inconsistencies'])
```

---

## Configuration

### Environment Variables

```bash
# SQL MCP Server (Remote on VM)
export SQL_MCP_URL="http://10.16.15.179:8787"

# Jira Configuration
export JIRA_URL="https://jira.nordstrom.com"
export JIRA_TOKEN="your_jira_api_token"
export JIRA_PROJECTS="APT,ANALYTICS"

# Logging
export LOG_LEVEL="INFO"  # DEBUG, INFO, WARNING, ERROR
```

### Configuration File (Future)
Currently uses environment variables. Config file support planned.

### Checking Current Config
```python
from orchestrator.config import config

print(f'SQL MCP URL: {config.sql_mcp_url}')
print(f'Jira URL: {config.jira_url}')
print(f'Jira Enabled: {config.jira_enabled}')
print(f'Tableau Enabled: {config.tableau_mcp_enabled}')
```

---

## MCP Clients

### SQL MCP Client
- **Type:** Remote HTTP
- **Endpoint:** `http://10.16.15.179:8787`
- **Protocol:** FastAPI REST API
- **Endpoints Used:**
  - `POST /query` - Execute SQL queries
  - `GET /tables` - List available tables
  - `GET /csv/list` - List exported CSV files

### Jira Client
- **Type:** REST API (not MCP)
- **Authentication:** Bearer token
- **Base URL:** Configurable via `JIRA_URL`

### Tableau MCP Client
- **Type:** Local MCP (via Warp)
- **Server ID:** `2c8fd075-5405-437f-b3a3-f46edc0bcbfe`
- **Requirements:** Tableau Desktop must be open in Warp

### Looker MCP Client
- **Type:** Local MCP (via Warp)
- **Requirements:** Looker MCP server configured in Warp

---

## Examples

### Example 1: Simple SQL Query
```bash
python3 -c "
from orchestrator.mcp_clients import SQLMCPClient
client = SQLMCPClient()
result = client.query('SELECT COUNT(*) as total FROM users', 'user_count')
print(f'Total users: {result.metric_value}')
"
```

### Example 2: Jira Issue Count
```bash
python3 -c "
from orchestrator.mcp_clients import JiraMCPClient
client = JiraMCPClient()
metrics = client.get_metrics('project = APT AND status = Open')
print(f'Open issues: {len(metrics)}')
"
```

### Example 3: Full Consistency Check
```bash
python -m orchestrator.main run_consistency_check \
  --jql "project = APT AND created >= -30d" \
  --sql "SELECT COUNT(*) as count FROM jira_issues WHERE project='APT' AND created >= DATE_SUB(NOW(), INTERVAL 30 DAY)" \
  > consistency_report.json
```

### Example 4: Interactive Session
```python
from orchestrator.mcp_clients import SQLMCPClient, JiraMCPClient

# Initialize clients
sql_client = SQLMCPClient()
jira_client = JiraMCPClient()

# Get SQL count
sql_result = sql_client.query(
    'SELECT COUNT(*) as bug_count FROM issues WHERE type="Bug"',
    'bug_count'
)

# Get Jira count
jira_metrics = jira_client.get_metrics('project = APT AND type = Bug')

# Compare
print(f'SQL bug count: {sql_result.metric_value}')
print(f'Jira bug count: {len(jira_metrics)}')
print(f'Difference: {abs(sql_result.metric_value - len(jira_metrics))}')
```

### Example 5: Checking Available Tables
```bash
python3 -c "
from orchestrator.mcp_clients import SQLMCPClient
client = SQLMCPClient()
result = client.query('SHOW TABLES', 'tables')
print('Available tables:')
for row in result.metadata['data_sample']:
    print(f'  - {list(row.values())[0]}')
"
```

### Example 6: Custom Orchestration
```python
from orchestrator.agents import AnalyticsOrchestrator
from orchestrator.mcp_clients import SQLMCPClient

orchestrator = AnalyticsOrchestrator()

# Custom workflow: Compare metrics across sources
jql = "project = APT AND status = 'In Progress'"
sql = "SELECT COUNT(*) as count FROM issues WHERE status = 'In Progress'"

result = orchestrator.run_consistency_check(
    jql=jql,
    sql=sql,
    dashboard_name=None,  # Skip Tableau
    looker_metrics=None   # Skip Looker
)

# Analyze results
if result.inconsistencies:
    print("⚠️  Inconsistencies detected:")
    for issue in result.inconsistencies:
        print(f"  - {issue}")
else:
    print("✅ All data sources are consistent")
```

---

## Data Models

### SQLMetric
```python
@dataclass
class SQLMetric:
    query: str              # SQL query executed
    metric_name: str        # Name of the metric
    metric_value: float     # Extracted numeric value
    timestamp: datetime     # When query was executed
    metadata: Dict[str, Any]  # Additional data (row_count, data_sample, etc.)
```

### JiraMetric
```python
@dataclass
class JiraMetric:
    issue_key: str          # Jira issue key (e.g., "APT-123")
    metric_name: str        # Type of metric (e.g., "story_points")
    metric_value: float     # Numeric value
    timestamp: datetime     # When fetched
    metadata: Dict[str, Any]  # Summary, status, etc.
```

### TableauSnapshot
```python
@dataclass
class TableauSnapshot:
    dashboard_name: str     # Name of dashboard
    screenshot_path: str    # Path to saved screenshot
    timestamp: datetime     # When captured
    metadata: Dict[str, Any]  # Additional info
```

### LookerMetric
```python
@dataclass
class LookerMetric:
    metric_name: str        # Name of metric
    metric_value: float     # Numeric value
    timestamp: datetime     # When fetched
    metadata: Dict[str, Any]  # Additional info
```

---

## Troubleshooting

### SQL MCP Connection Issues
```bash
# Test connectivity
curl http://10.16.15.179:8787/

# Test query
curl -X POST http://10.16.15.179:8787/query \
  -H "Content-Type: application/json" \
  -d '{"sql": "SELECT 1 as test"}'
```

### Jira Authentication Issues
```bash
# Check token
echo $JIRA_TOKEN

# Test with Python
python3 -c "
from orchestrator.config import config
print(f'Jira URL: {config.jira_url}')
print(f'Token set: {bool(config.jira_token)}')
"
```

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL="DEBUG"
python -m orchestrator.main run_consistency_check
```

---

## Additional Resources

- **WARP.md**: Project-specific Warp agent instructions
- **README.md**: Project overview and architecture
- **Source code**: `/orchestrator/` directory
  - `main.py`: CLI entry point
  - `workflows.py`: Predefined workflows
  - `agents.py`: Orchestration logic
  - `mcp_clients.py`: MCP client implementations
  - `models.py`: Data models
  - `config.py`: Configuration management
