# Quick Start - APT Breakfix Analytics

## Current Status

✅ **Configured for APT Project** - "712 - Break Fix" and similar tickets  
✅ **78 Breakfix Tickets Found**:
- 2 New
- 2 In Progress  
- 69 Closed
- 5 Cancelled

## Quick Commands

### Basic Breakfix Query
```bash
python3 -m orchestrator.main run_consistency_check
```

### With Expected Counts (from Tableau)
```bash
python3 -m orchestrator.main run_consistency_check \
  --expected-counts '{"New": 2, "In Progress": 2, "Closed": 69, "TOTAL": 78}'
```

### JSON Output
```bash
python3 -m orchestrator.main run_consistency_check --format json
```

### Custom JQL Queries
```bash
# Only New breakfix tickets
python3 -m orchestrator.main run_consistency_check \
  --jql "project = APT AND summary ~ 'Break' AND status = 'New'"

# Breakfix tickets from last 30 days
python3 -m orchestrator.main run_consistency_check \
  --jql "project = APT AND summary ~ 'Break' AND created >= -30d"

# Specific breakfix ticket (e.g., 712)
python3 -m orchestrator.main run_consistency_check \
  --jql "project = APT AND summary ~ '712'"
```

## Environment Variables

Set these in your `.zshrc` or `.bashrc`:
```bash
export JIRA_TOKEN="your-jira-api-token"
export JIRA_PROJECTS="APT"
```

## Current Breakfix Status

| Status | Count |
|--------|-------|
| New | 2 |
| In Progress | 2 |
| Closed | 69 |
| Cancelled | 5 |
| **TOTAL** | **78** |

## Next Steps

1. **Integrate with Tableau Desktop MCP** - Capture dashboard screenshots
2. **Add SQL MCP** - Query database for validation
3. **Set up Looker MCP** - Fetch metric definitions
4. **Test Inconsistency Detection** - Compare Tableau vs Jira counts

## Inconsistency Detection Example

When Tableau shows different counts than Jira:
```bash
python3 -m orchestrator.main run_consistency_check \
  --expected-counts '{"New": 10, "In Progress": 5, "Closed": 60, "TOTAL": 80}'
```

Output will show:
- 🔴 CRITICAL inconsistencies (>10 difference)
- 🟠 HIGH inconsistencies (>5 difference)
- 🟡 MEDIUM inconsistencies (>2 difference)
- 🟢 LOW inconsistencies (≤2 difference)
