# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

AI Analytics Orchestrator coordinates multiple MCP (Model Context Protocol) servers to perform analytics validation and reasoning across Jira, SQL databases, Tableau, and Looker.

## Common Commands

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Configure SQL MCP endpoint
export SQL_MCP_URL="http://your-vm-ip:8080"
```

### Running the Orchestrator
```bash
# Basic consistency check
python -m orchestrator.main run_consistency_check

# Consistency check with all parameters
python -m orchestrator.main run_consistency_check \
  --jql "project = ANALYTICS" \
  --sql "SELECT COUNT(*) as total FROM metrics WHERE date >= '2024-01-01'" \
  --dashboard "analytics_overview" \
  --looker-metrics "revenue,users,conversion_rate"
```

### Development
```bash
# Run from project root using module syntax
python -m orchestrator.main <command>

# Activate virtual environment (if using venv)
source venv/bin/activate
```

## Architecture

### Layered Design
The orchestrator follows a 5-layer architecture where each layer has a specific responsibility:

1. **CLI Layer** (`main.py`) - Argument parsing and command routing
2. **Workflow Layer** (`workflows.py`) - High-level analytical workflows (consistency checks, RCA, metric validation)
3. **Orchestration Layer** (`agents.py`) - Coordinates MCP calls and performs reasoning over aggregated results
4. **Client Layer** (`mcp_clients.py`) - MCP server communication abstractions
5. **Model Layer** (`models.py`) - Shared data schemas and type definitions

### Data Flow
- User invokes CLI command → Workflow instantiates Orchestrator → Orchestrator calls multiple MCP clients in parallel → Results aggregated → Reasoning logic detects inconsistencies → JSON output returned

### MCP Integration Architecture
- **Local MCPs**: Jira, Tableau, Looker run as local processes (stdio-based communication expected)
- **Remote MCP**: SQL MCP runs on a VM and is accessed via HTTP
- `SQLMCPClient` uses `requests` for HTTP calls with configurable timeout
- Other clients expect MCP SDK integration (currently placeholder implementations)

### Key Design Patterns
- **Client wrapper pattern**: Each MCP server has a dedicated client class that encapsulates communication details
- **Result aggregation**: `AnalyticsOrchestrator` collects data from all sources before reasoning
- **Workflow abstraction**: Complex analytical workflows are predefined in `WorkflowRunner` to standardize execution

## Module Responsibilities

### `config.py`
- Manages MCP endpoint URLs and application settings
- Uses environment variables for configuration (`SQL_MCP_URL`, `LOG_LEVEL`)
- Exposes global `config` object and `load_config()` function
- Future: Will support loading from config files

### `mcp_clients.py`
- Contains four client classes: `SQLMCPClient`, `JiraMCPClient`, `TableauMCPClient`, `LookerMCPClient`
- All methods return typed model objects (not raw JSON)
- SQL client uses HTTP requests; local clients will use MCP SDK
- Current implementations are placeholders returning mock data

### `agents.py`
- `AnalyticsOrchestrator` is the main orchestration class
- `run_consistency_check()` coordinates parallel MCP calls
- `_detect_inconsistencies()` contains reasoning logic for finding data discrepancies
- Future: Add methods for RCA and anomaly detection

### `workflows.py`
- `WorkflowRunner` defines reusable analytical workflows
- `consistency_check_workflow()` is currently implemented
- `root_cause_analysis_workflow()` and `metric_validation_workflow()` are stubs
- Workflows convert orchestrator results to dictionaries for JSON serialization

### `models.py`
- Dataclass-based models for type safety
- Core models: `JiraMetric`, `SQLMetric`, `TableauSnapshot`, `LookerMetric`
- `ConsistencyCheckResult` aggregates all source data and inconsistencies
- All models include `metadata` dict for extensibility

### `main.py`
- CLI entry point using `argparse`
- Supports subcommands (currently only `run_consistency_check`)
- Converts CLI arguments to workflow parameters
- Outputs results as formatted JSON

## Current State

### Implemented
- Complete layered architecture with all modules
- CLI with `run_consistency_check` command
- MCP client wrapper interfaces
- Data models and type definitions
- Workflow framework

### TODO (as noted in code)
- Actual MCP SDK integration in `mcp_clients.py`
- Real inconsistency detection logic in `agents.py`
- RCA workflow implementation
- Metric validation workflow implementation
- Config file support
- Logging infrastructure
- Unit tests
- Error handling and retries

## Environment Variables

- `SQL_MCP_URL`: HTTP endpoint for remote SQL MCP server (default: `http://localhost:8080`)
- `LOG_LEVEL`: Logging verbosity (default: `INFO`)

## Local MCPs Required

The orchestrator expects these MCP servers to be running locally:
- Jira MCP server
- Tableau MCP server  
- Looker MCP server

The SQL MCP runs remotely on a VM and is accessed via HTTP.
