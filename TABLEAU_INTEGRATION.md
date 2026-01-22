# Tableau Desktop MCP Integration

This document describes how the AI Analytics Orchestrator integrates with Tableau Desktop via the Model Context Protocol (MCP).

## Overview

The orchestrator can capture screenshots of Tableau Desktop dashboards during consistency checks, enabling visual validation of data quality metrics alongside Jira and SQL data.

## Architecture

### Components

1. **Tableau Desktop MCP Server** (`TableauDesktop`)
   - Server ID: `7fd0dc49-3cd9-42a0-a3c4-1bbcba260a0a`
   - Runs as local MCP server communicating with Tableau Desktop
   - Provides three main tools:
     - `take_screenshot` - Capture current Tableau window
     - `analyze_screen` - Analyze visible content
     - `smart_troubleshoot` - Multi-view troubleshooting

2. **Tableau Workflow** (`orchestrator/tableau_workflow.py`)
   - High-level workflow for capturing and analyzing dashboards
   - Integrates with Warp Agent Mode for MCP tool calls
   - Manages screenshot paths and metadata

3. **Tableau MCP Integration** (`orchestrator/tableau_mcp_integration.py`)
   - Low-level integration helpers
   - Handles MCP communication details

## Usage

### From Python Code

```python
from orchestrator.tableau_workflow import TableauWorkflow

# Initialize workflow
workflow = TableauWorkflow()

# Capture a dashboard screenshot
snapshot = workflow.capture_dashboard_screenshot("APT_Breakfix_Dashboard")
print(f"Screenshot saved to: {snapshot.screenshot_path}")

# Analyze current dashboard state
analysis = workflow.analyze_dashboard("consistency check")
```

### Quick Capture

```python
from orchestrator.tableau_workflow import capture_tableau_screenshot_now

# Quick one-liner to capture screenshot
path = capture_tableau_screenshot_now("my_dashboard")
```

### From Command Line

```bash
# Capture screenshot with custom name
python capture_tableau.py APT_Dashboard

# Capture with custom save path
python capture_tableau.py APT_Dashboard --save-path /path/to/screenshot.png

# Get JSON output
python capture_tableau.py APT_Dashboard --json
```

### During Consistency Checks

The Tableau integration is automatically used during consistency checks when enabled:

```bash
python -m orchestrator.main run_consistency_check \
  --dashboard "APT_Breakfix_Dashboard"
```

## Integration with Warp Agent Mode

When running in Warp Agent Mode, the orchestrator can make direct calls to the Tableau Desktop MCP server. The workflow uses the `call_mcp_tool` function to:

1. Capture screenshots of active Tableau dashboards
2. Extract visible metric values
3. Analyze dashboard layout and data
4. Troubleshoot visualization issues

## Configuration

Tableau MCP settings are in `orchestrator/config.py`:

```python
# Tableau MCP Configuration
tableau_mcp_enabled: bool = True
tableau_mcp_server_id: str = "7fd0dc49-3cd9-42a0-a3c4-1bbcba260a0a"
```

## Screenshot Storage

Screenshots are saved to:
- **Default location**: `{project_root}/data/tableau_{dashboard_name}_{timestamp}.png`
- **Custom location**: Specify `save_path` parameter

Example paths:
- `/Users/nrjs/Desktop/ai_analytics_orchestrator/data/tableau_APT_Breakfix_Dashboard_20260122_092415.png`
- `/var/folders/.../T/tableau_main_20260122_091234.png` (temporary)

## MCP Tools Available

### 1. take_screenshot

Captures the current Tableau Desktop window.

**Parameters:**
- `save_path` (optional): Custom path to save screenshot

**Returns:**
- Screenshot file path
- File size
- Success status

### 2. analyze_screen

Analyzes what's currently visible in Tableau Desktop.

**Parameters:**
- `purpose` (optional): Purpose of analysis (e.g., "error troubleshooting", "dashboard review")

**Returns:**
- Analysis of visible elements
- Identified metrics and values
- Dashboard state

### 3. smart_troubleshoot

Intelligent troubleshooting that captures multiple screenshots and analyzes for issues.

**Parameters:** None

**Returns:**
- Multiple screenshot captures
- Issue detection
- Recommendations

## Example: Complete Consistency Check Workflow

```python
from orchestrator.workflows import WorkflowRunner
from orchestrator.tableau_workflow import TableauWorkflow

# Initialize
runner = WorkflowRunner()
tableau = TableauWorkflow()

# 1. Capture Tableau dashboard
tableau_snapshot = tableau.capture_dashboard_screenshot("APT_Breakfix")

# 2. Run full consistency check
result = runner.consistency_check_workflow({
    "jql": "project = APT AND summary ~ 'Break'",
    "tableau_dashboard": "APT_Breakfix",
    "expected_status_counts": {
        "New": 2,
        "In Progress": 2,
        "Closed": 69,
        "TOTAL": 78
    }
})

# 3. Result includes Tableau screenshot path
print(f"Tableau screenshot: {result['tableau_snapshot']['path']}")
print(f"Inconsistencies: {len(result['inconsistencies'])}")
```

## Troubleshooting

### Tableau Desktop Not Detected

If Tableau Desktop is not running:

```bash
# Check if Tableau is running
ps aux | grep -i tableau | grep -v grep

# Start Tableau Desktop
open -a "Tableau Desktop 2023.1"
```

### MCP Server Not Responding

Check MCP server status:

```bash
# View MCP processes
ps aux | grep tableau_mcp

# Check MCP server logs
tail -f ~/mcp-servers/tableau/*.log
```

### Screenshot Not Capturing

1. Ensure Tableau Desktop window is visible (not minimized)
2. Verify MCP server is running
3. Check file permissions for save directory

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                  AI Analytics Orchestrator                   │
│                                                               │
│  ┌──────────────┐       ┌──────────────┐                    │
│  │   Workflows  │──────▶│   Tableau    │                    │
│  │              │       │   Workflow   │                    │
│  └──────────────┘       └──────┬───────┘                    │
│                                 │                            │
│                                 ▼                            │
│                        ┌────────────────┐                    │
│                        │  Tableau MCP   │                    │
│                        │  Integration   │                    │
│                        └────────┬───────┘                    │
└─────────────────────────────────┼───────────────────────────┘
                                  │
                                  │ MCP Protocol (stdio)
                                  │
                         ┌────────▼───────────┐
                         │  Tableau Desktop   │
                         │    MCP Server      │
                         │                    │
                         │  • take_screenshot │
                         │  • analyze_screen  │
                         │  • troubleshoot    │
                         └────────┬───────────┘
                                  │
                         ┌────────▼───────────┐
                         │  Tableau Desktop   │
                         │   Application      │
                         └────────────────────┘
```

## Status

- ✅ Tableau Desktop MCP Server: Running
- ✅ Integration Workflow: Implemented
- ✅ Screenshot Capture: Working
- ✅ Warp Agent Mode: Compatible
- ✅ Consistency Check Integration: Ready

## Next Steps

1. Add OCR to extract metric values from screenshots
2. Implement visual diff for dashboard changes
3. Add dashboard state validation
4. Create automated dashboard health checks
