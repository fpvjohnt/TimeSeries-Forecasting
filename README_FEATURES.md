# AI Analytics Orchestrator - New Features Guide

This guide covers all the newly added features to the AI Analytics Orchestrator.

## Table of Contents
- [Quick Start](#quick-start)
- [Phase 1: Enhanced CLI Features](#phase-1-enhanced-cli-features)
- [Phase 2: Web Dashboard](#phase-2-web-dashboard)
- [Configuration](#configuration)
- [Deployment](#deployment)

## Quick Start

### Installation

```bash
# Install all dependencies
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run a simple consistency check
python -m orchestrator.main run_consistency_check

# Export to Excel
python -m orchestrator.main run_consistency_check --output report.xlsx

# Send Slack alerts
python -m orchestrator.main run_consistency_check --alert slack

# Schedule checks every 6 hours
python -m orchestrator.main schedule --interval 6 --alert slack
```

## Phase 1: Enhanced CLI Features

### 1. Excel Export

Export consistency check results to a formatted Excel file with multiple sheets.

```bash
# Basic export
python -m orchestrator.main run_consistency_check --output report.xlsx

# With parameters
python -m orchestrator.main run_consistency_check \
  --jql "project = APT" \
  --output weekly_report.xlsx
```

**Excel file contains:**
- Summary sheet with status breakdown
- Jira Data sheet with all Jira metrics
- SQL Data sheet with database metrics
- Tableau Data sheet with dashboard info
- Looker Data sheet with Looker metrics
- Inconsistencies sheet (color-coded by severity)

### 2. Slack/Email Alerts

Send automatic alerts when inconsistencies are detected.

#### Slack Setup

```bash
# Set webhook URL
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"

# Run with Slack alerts
python -m orchestrator.main run_consistency_check --alert slack

# Set custom threshold (only alert if 3+ inconsistencies)
python -m orchestrator.main run_consistency_check --alert slack --alert-threshold 3
```

#### Email Setup

```bash
# Configure SMTP settings
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER="your-email@example.com"
export SMTP_PASSWORD="your-app-password"
export EMAIL_FROM="your-email@example.com"
export EMAIL_TO="team@example.com,manager@example.com"

# Run with email alerts
python -m orchestrator.main run_consistency_check --alert email
```

#### Send Both

```bash
python -m orchestrator.main run_consistency_check --alert both
```

### 3. Automated Scheduling

Schedule consistency checks to run automatically at regular intervals.

#### In-Process Scheduling

Runs checks in a persistent Python process:

```bash
# Run checks every 6 hours with Slack alerts
python -m orchestrator.main schedule --interval 6 --alert slack

# Run checks every 12 hours, only alert on mismatch
python -m orchestrator.main schedule \
  --interval 12 \
  --alert slack \
  --alert-on-mismatch

# With custom parameters
python -m orchestrator.main schedule \
  --interval 4 \
  --jql "project = APT" \
  --alert both \
  --data-dir /path/to/results
```

#### Cron-Based Scheduling

Generate a crontab entry for system-level scheduling:

```bash
# Generate crontab entry for every 6 hours
python -m orchestrator.main schedule --mode cron --cron "0 */6 * * *" --alert slack

# Copy the output and add to crontab:
# crontab -e
```

**Scheduled checks automatically:**
- Save results to SQLite database
- Send alerts only when issues found (if --alert-on-mismatch)
- Log to files in data directory

## Phase 2: Web Dashboard

### Starting the Web Dashboard

```bash
# Start the web server
python web/run_server.py

# Server will run on http://localhost:8000
# API docs available at http://localhost:8000/docs
```

### Dashboard Pages

#### 1. Status Dashboard (/)

Shows real-time data quality overview:
- Quality scores for each data source (Jira, SQL, Tableau, Looker)
- Last check timestamp
- Total checks run
- Current inconsistencies count
- Auto-refreshes every 5 minutes

#### 2. Run Checks (/run)

Interactive form to configure and execute checks:
- Select data sources to check
- Configure JQL, SQL, Tableau, and Looker parameters
- Run checks and see immediate results
- Automatically redirects to history after completion

#### 3. History (/history)

View all past consistency checks:
- Chronological list of checks
- Status indicators (✓ or ⚠️)
- Inconsistencies count
- Sources checked
- Detailed metrics per check

### API Endpoints

The dashboard exposes a REST API:

```bash
# Get status overview
curl http://localhost:8000/api/status

# Run a check
curl -X POST http://localhost:8000/api/checks/run \
  -H "Content-Type: application/json" \
  -d '{"jql": "project = APT"}'

# Get check history
curl http://localhost:8000/api/checks/history?limit=20

# Get specific check details
curl http://localhost:8000/api/checks/1
```

Full API documentation: http://localhost:8000/docs

## Configuration

### Environment Variables

Create a `.env` file or export these variables:

```bash
# MCP Endpoints
SQL_MCP_URL=http://10.16.15.179:8787
JIRA_URL=https://jira.nordstrom.com
JIRA_TOKEN=your-token-here

# Alerting
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
ALERT_THRESHOLD=1  # Minimum inconsistencies to trigger alert

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@example.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=orchestrator@example.com
EMAIL_TO=team@example.com,manager@example.com

# Application
LOG_LEVEL=INFO
```

### Database

Results are stored in `data/orchestrator.db` (SQLite).

**Cleanup old data:**
```python
from web.database import Database
db = Database()
deleted = db.delete_old_checks(days=30)  # Delete checks older than 30 days
```

## Deployment

### Local Deployment

```bash
# Install dependencies
pip install -r requirements.txt

# Start web server
python web/run_server.py
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Production Considerations

1. **Reverse Proxy**: Use nginx or Apache to proxy to the FastAPI server
2. **HTTPS**: Configure SSL certificates for secure connections
3. **Database**: SQLite is suitable for low-to-medium volume. Consider PostgreSQL for high volume.
4. **Monitoring**: Set up health check monitoring on `/health` endpoint
5. **Backups**: Regularly backup `data/orchestrator.db` and check result files

### Systemd Service (Linux)

Create `/etc/systemd/system/orchestrator.service`:

```ini
[Unit]
Description=AI Analytics Orchestrator
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/ai_analytics_orchestrator
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/python web/run_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable orchestrator
sudo systemctl start orchestrator
```

## Examples

### Complete Workflow

```bash
# 1. Configure environment
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/..."
export JIRA_TOKEN="your-token"

# 2. Run manual check with Excel export and alerts
python -m orchestrator.main run_consistency_check \
  --jql "project = APT AND created >= -7d" \
  --output weekly_report.xlsx \
  --alert slack

# 3. Start scheduled checks (every 6 hours)
python -m orchestrator.main schedule --interval 6 --alert both

# 4. Start web dashboard (separate terminal)
python web/run_server.py
```

### Integration with CI/CD

```yaml
# .github/workflows/data-quality.yml
name: Data Quality Check
on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run consistency check
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
          JIRA_TOKEN: ${{ secrets.JIRA_TOKEN }}
        run: |
          python -m orchestrator.main run_consistency_check \
            --alert slack \
            --output report.xlsx
      - name: Upload report
        uses: actions/upload-artifact@v2
        with:
          name: consistency-report
          path: report.xlsx
```

## Troubleshooting

### Common Issues

**1. Excel export fails**
```bash
pip install openpyxl
```

**2. Slack alerts not sending**
- Verify webhook URL is correct
- Check Slack webhook permissions
- Test with curl: `curl -X POST -H 'Content-Type: application/json' -d '{"text":"test"}' YOUR_WEBHOOK_URL`

**3. Email alerts not sending**
- Enable "Less secure app access" or use app-specific password
- Verify SMTP settings
- Check firewall rules for SMTP port

**4. Web dashboard not loading**
- Ensure port 8000 is available
- Check `python web/run_server.py` output for errors
- Verify all dependencies installed

**5. Database errors**
- Delete `data/orchestrator.db` to reset
- Check write permissions on `data/` directory

## Support

For issues or questions:
1. Check logs in `data/` directory
2. Review error messages in console output
3. Verify environment variables are set correctly
4. Consult API docs at http://localhost:8000/docs
