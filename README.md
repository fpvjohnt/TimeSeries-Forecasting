# AI Analytics Orchestrator

A local AI orchestration application that coordinates multiple MCP (Model Context Protocol) servers to perform analytics validation and reasoning.

## Overview

This orchestrator coordinates calls to multiple data sources through MCP servers:
- **Jira** (local MCP) - Pull metrics and issue data
- **SQL Database** (remote MCP via HTTP on VM) - Query analytical data
- **Tableau** (local MCP) - Capture dashboard screenshots
- **Looker** (local MCP) - Fetch metric definitions

The orchestrator treats MCPs as tools and performs reasoning over the aggregated results to validate consistency, perform root cause analysis, and analyze metrics.

## Project Structure

```
ai_analytics_orchestrator/
├── orchestrator/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # CLI entry point
│   ├── config.py            # MCP endpoints + settings
│   ├── mcp_clients.py       # Wrappers for MCP servers
│   ├── agents.py            # Reasoning + orchestration logic
│   ├── workflows.py         # Consistency checks, RCA, analysis flows
│   └── models.py            # Shared data schemas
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

3. **Ensure local MCPs are running:**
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
✅ MCP client wrappers (placeholder implementations)
✅ Orchestration and workflow framework

🔲 Actual MCP integration (TODO)
🔲 Inconsistency detection logic (TODO)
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

- `SQL_MCP_URL`: URL for remote SQL MCP server (default: http://localhost:8080)
- `LOG_LEVEL`: Logging level (default: INFO)

## Architecture

The orchestrator follows a layered architecture:

1. **CLI Layer** (`main.py`) - User interface
2. **Workflow Layer** (`workflows.py`) - Predefined analytical workflows
3. **Orchestration Layer** (`agents.py`) - Coordinates MCP calls and reasoning
4. **Client Layer** (`mcp_clients.py`) - MCP server communication
5. **Model Layer** (`models.py`) - Data schemas

## License

TODO: Add license
