# Analytics validation and time series forecasting

A Python and R prototype for investigating inconsistent metrics across ticketing, SQL and business intelligence tools. The workflow brings together Jira issue counts, SQL results and dashboard definitions. An R service supports statistical analysis and forecasting.

**[Example queries](QUERY_EXAMPLES.md) · [R analytics setup](R_ANALYTICS_QUICKSTART.md) · [Command-line usage](USAGE.md)**

The project is under development. Live integrations require configured data sources. Enhanced discrepancy detection and root cause analysis are still in progress.

## Overview

This orchestrator coordinates calls to multiple data sources through MCP servers:
- **Jira** (local MCP) - Pull metrics and issue data
- **SQL Database** (remote MCP via HTTP on VM) - Query analytical data
- **Tableau** (local MCP) - Capture dashboard screenshots
- **Looker** (local MCP) - Fetch metric definitions
- **R Analytics** (remote MCP via HTTP) - Statistical analysis, forecasting, mixed models

The orchestrator treats MCPs as tools and performs reasoning over the aggregated results to validate consistency, perform root cause analysis, and analyze metrics with advanced statistical methods.

## Project Structure

```
ai_analytics_orchestrator/
├── orchestrator/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # CLI entry point
│   ├── config.py            # MCP endpoints + settings
│   ├── mcp_clients.py       # Wrappers for MCP servers (includes R Analytics)
│   ├── agents.py            # Reasoning + orchestration logic
│   ├── workflows.py         # Consistency checks, RCA, analysis flows
│   └── models.py            # Shared data schemas
├── r_analytics_mcp/
│   ├── server.R             # R Analytics MCP server
│   ├── run_server.R         # Server startup script
│   ├── install_packages.R   # R package installation
│   └── README.md            # R Analytics documentation
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Jira and MCP endpoints:**
   
   Set environment variables:
   ```bash
   # Jira Configuration (required)
   export JIRA_TOKEN="your-jira-api-token"
   export JIRA_PROJECTS="APT"  # Default project for breakfix
   
   # SQL MCP (optional - for remote database queries)
   export SQL_MCP_URL="http://your-vm-ip:8080"
   ```

3. **Set up R Analytics MCP server (optional but recommended):**
   ```bash
   cd r_analytics_mcp
   Rscript install_packages.R
   Rscript run_server.R  # Runs on port 8888 by default
   ```
   
   Or set custom port:
   ```bash
   export R_ANALYTICS_PORT=9999
   export R_ANALYTICS_MCP_URL="http://localhost:9999"
   Rscript run_server.R
   ```

4. **Ensure local MCPs are running:**
   - Jira MCP server
   - Tableau MCP server
   - Looker MCP server

## Usage

### Run Consistency Check

Execute a consistency check for APT breakfix issues (default behavior):

```bash
python3 -m orchestrator.main run_consistency_check
```

This will query all APT tickets with "Break" in the summary (78 tickets as of now).

#### Options:

- `--jql`: JQL query for Jira metrics
- `--sql`: SQL query for database metrics
- `--dashboard`: Tableau dashboard name to capture (default: "main")
- `--looker-metrics`: Comma-separated list of Looker metrics to fetch

#### Examples:

**Basic breakfix query with expected counts:**
```bash
python3 -m orchestrator.main run_consistency_check \
  --expected-counts '{"New": 2, "In Progress": 2, "Closed": 69, "TOTAL": 78}'
```

**Custom JQL query:**
```bash
python3 -m orchestrator.main run_consistency_check \
  --jql "project = APT AND summary ~ 'Break' AND status = 'New'"
```

**JSON output format:**
```bash
python3 -m orchestrator.main run_consistency_check --format json
```

### Output

The consistency check returns a JSON structure with:
- Jira metrics
- SQL query results
- Tableau screenshot path
- Looker metric definitions
- Detected inconsistencies

## Development

### Current Implementation Status

✅ Initial project structure
✅ Basic CLI command: `run_consistency_check`
✅ MCP client wrappers for all data sources
✅ Orchestration and workflow framework
✅ R Analytics MCP server with statistical analysis
✅ Jira REST API integration
✅ SQL MCP integration
✅ Cross-validation and forecasting with R

🔲 Enhanced inconsistency detection logic (TODO)
🔲 Root cause analysis workflow (TODO)
🔲 Metric validation workflow (TODO)

### Next Steps

1. Implement actual MCP calls in `mcp_clients.py`
2. Add reasoning logic in `agents.py` for inconsistency detection
3. Implement RCA and metric validation workflows
4. Add configuration file support
5. Add logging and error handling
6. Add unit tests

## Configuration

Configuration is managed via `config.py` and can be customized through:
- Environment variables
- Configuration file (TODO)

### Environment Variables

- `SQL_MCP_URL`: URL for remote SQL MCP server (set this to your deployment URL)
- `R_ANALYTICS_MCP_URL`: URL for R Analytics MCP server (default: http://localhost:8888)
- `R_ANALYTICS_PORT`: Port for R Analytics server (default: 8888)
- `JIRA_TOKEN`: Jira API token for authentication
- `JIRA_PROJECTS`: Comma-separated list of Jira projects (default: APT)
- `LOG_LEVEL`: Logging level (default: INFO)

## Architecture

The orchestrator follows a layered architecture:

1. **CLI Layer** (`main.py`) - User interface
2. **Workflow Layer** (`workflows.py`) - Predefined analytical workflows
3. **Orchestration Layer** (`agents.py`) - Coordinates MCP calls and reasoning
4. **Client Layer** (`mcp_clients.py`) - MCP server communication
5. **Model Layer** (`models.py`) - Data schemas
