# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

AI Analytics Orchestrator coordinates multiple MCP (Model Context Protocol) servers to perform analytics validation and reasoning across Jira, SQL databases, Tableau, Looker, and R Analytics for statistical analysis.

## Common Commands

### Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure MCP endpoints
export SQL_MCP_URL="http://your-vm-ip:8080"
export R_ANALYTICS_MCP_URL="http://localhost:8888"

# Set up R Analytics MCP server (optional)
cd r_analytics_mcp
Rscript install_packages.R
Rscript run_server.R  # Or use ./start.sh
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
- **Remote MCPs**: 
  - SQL MCP runs on a VM and is accessed via HTTP
  - R Analytics MCP runs locally or remotely via HTTP (plumber-based REST API)
- `SQLMCPClient` and `RAnalyticsMCPClient` use `requests` for HTTP calls with configurable timeout
- R Analytics MCP provides statistical analysis, forecasting, mixed models, and cross-validation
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
- Contains five client classes: `SQLMCPClient`, `JiraMCPClient`, `TableauMCPClient`, `LookerMCPClient`, `RAnalyticsMCPClient`
- All methods return typed model objects (not raw JSON)
- SQL and R Analytics clients use HTTP requests for remote communication
- R Analytics client provides:
  - Time series forecasting (ARIMA, ETS, Prophet, TBATS)
  - Statistical tests (t-test, ANOVA, chi-square, Wilcoxon, Kruskal-Wallis)
  - Mixed effects models (lme4, nlme)
  - Model inference (linear, logistic, Poisson)
  - Cross-validation across data sources
  - Statistical report generation
- Jira client uses REST API with authentication
- Local clients (Tableau, Looker) will use MCP SDK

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
- Core models: `JiraMetric`, `SQLMetric`, `TableauSnapshot`, `LookerMetric`, `RAnalyticsResult`
- `RAnalyticsResult` supports multiple analysis types with flexible result structure
- `ConsistencyCheckResult` aggregates all source data including R analytics results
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
- MCP client wrapper interfaces for all data sources
- R Analytics MCP server with full statistical capabilities
- Jira REST API integration
- SQL MCP integration
- Data models and type definitions including R Analytics
- Workflow framework with R Analytics cross-validation
- Automatic forecasting when sufficient historical data exists

### TODO (as noted in code)
- MCP SDK integration for Tableau and Looker (currently placeholders)
- Enhanced inconsistency detection with statistical significance testing
- RCA workflow implementation leveraging R statistical tests
- Metric validation workflow with R model inference
- Config file support
- Logging infrastructure
- Unit tests for all clients and workflows
- Error handling and retries for R Analytics calls

## Environment Variables

- `SQL_MCP_URL`: HTTP endpoint for remote SQL MCP server (default: `http://10.16.15.179:8787`)
- `R_ANALYTICS_MCP_URL`: HTTP endpoint for R Analytics MCP server (default: `http://localhost:8888`)
- `R_ANALYTICS_PORT`: Port for R Analytics server (default: `8888`)
- `JIRA_TOKEN`: Jira API token for authentication
- `JIRA_PROJECTS`: Comma-separated list of Jira projects (default: `APT`)
- `LOG_LEVEL`: Logging verbosity (default: `INFO`)

## MCP Servers

### Local MCPs
The orchestrator expects these MCP servers to be running locally:
- Jira MCP server
- Tableau MCP server  
- Looker MCP server

### Remote MCPs
- **SQL MCP**: Runs on a VM (10.16.15.179:8787) and is accessed via HTTP
- **R Analytics MCP**: Can run locally (default port 8888) or remotely via HTTP
  - Start with: `cd r_analytics_mcp && ./start.sh`
  - Provides statistical analysis, forecasting, mixed models, and cross-validation
  - See `r_analytics_mcp/README.md` for detailed documentation
