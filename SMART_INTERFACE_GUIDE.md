# Smart Interface Enhancement Guide

## ✨ What's New

The AI Analytics Orchestrator now features an intelligent, user-friendly interface that eliminates the need for manual query writing!

## 🎯 Enhanced Features

### 1. Smart Jira Interface
**Before:** Had to write JQL queries manually
**Now:** 
- **Dropdown Project Selection** - Choose from APT, Engineering, Operations
- **Dropdown Epic Selection** - Select Breakfix, Features, or Tech Debt
- **Live Ticket Preview** - See active tickets with status breakdown in real-time
- **Status Summary** - Visual count of Open, In Progress, To Do tickets

**How to use:**
1. Open http://localhost:8000/run
2. Select your project (e.g., APT)
3. Select your epic (e.g., Breakfix)
4. Preview shows automatically with ticket counts and list

### 2. Natural Language SQL Queries
**Before:** Had to write SQL queries manually
**Now:**
- **Plain English Questions** - Just type what you want to know
- **Auto-Generate SQL** - System converts to proper SQL automatically
- **Parameter Detection** - Shows what it understood from your question
- **SQL Preview** - See the generated query before running

**Examples:**
```
"How many open tickets in APT for December?"
→ Generates: SELECT COUNT(*) as total_tickets FROM jira_tickets 
   WHERE project = 'APT' AND status IN ('Open', 'In Progress', 'To Do') 
   AND sys_created_on >= '2024-12-01' AND sys_created_on < '2025-01-01'

"Show me all 2025 monthly totals"
→ Generates monthly breakdown query for 2025

"Count tickets in AP Technology for 2024"
→ Generates year-long count query
```

### 3. Smart Tableau Dashboard Selector
**Before:** Had to type dashboard names manually
**Now:**
- **Dropdown List** - All available dashboards shown
- **Dashboard Titles** - See descriptive names, not just IDs
- **Auto-Validation** - Selected dashboard validated against data sources

**Available Dashboards:**
- Main Analytics Dashboard
- APT Breakfix Dashboard
- Monthly Trends
- Data Quality Metrics

### 4. Smart Looker Metrics Selection
**Before:** Had to type comma-separated metric names
**Now:**
- **Visual Checkboxes** - Select metrics by clicking
- **Metric Descriptions** - See what each metric does
- **Metric Types** - Shows if it's sum, count, average, etc.

**Available Metrics:**
- ✓ Total Revenue (sum)
- ✓ Active Users (count_distinct)
- ✓ Conversion Rate (percentage)
- ✓ Ticket Volume (count)
- ✓ Average Resolution Time (average)

## 🚀 How to Use the Smart Interface

### Step-by-Step Guide

1. **Start the Server**
   ```bash
   source venv/bin/activate
   python web/run_server.py
   ```

2. **Open Your Browser**
   Navigate to: http://localhost:8000/run

3. **Configure Jira (Optional)**
   - Select Project → APT
   - Select Epic → Breakfix
   - View live preview of active tickets

4. **Ask SQL Question (Optional)**
   - Type: "How many open tickets in APT for December?"
   - Click "🔍 Parse Query"
   - Review generated SQL

5. **Select Tableau Dashboard (Optional)**
   - Choose from dropdown: "APT Breakfix Dashboard"

6. **Select Looker Metrics (Optional)**
   - Check: Revenue, Users, Ticket Volume

7. **Run Smart Check**
   - Click "🚀 Run Smart Check"
   - System automatically builds all queries
   - Results saved to history

## 📊 Visual Preview Features

### Jira Ticket Preview
When you select a project and epic, you'll see:

```
Active Tickets Preview
┌─────────────────────────────────┐
│  52        15        8        12 │
│ Total    Open  In Progress  To Do│
└─────────────────────────────────┘

Key         Summary                    Status
APT-1234   Fix login issue            Open
APT-1235   Update dashboard           In Progress
APT-1236   Database migration         To Do
...
```

### SQL Query Preview
When you parse a natural language question, you'll see:

```
Generated SQL:
┌────────────────────────────────────────┐
│ SELECT COUNT(*) as total_tickets      │
│ FROM jira_tickets                     │
│ WHERE project = 'APT'                 │
│ AND status IN ('Open', 'In Progress')│
│ AND sys_created_on >= '2024-12-01'   │
└────────────────────────────────────────┘

Detected Parameters:
• project: APT
• status: open
• month: 12
• month_name: December
```

## 🎨 New API Endpoints

The smart interface is powered by new API endpoints:

```bash
# Get available projects
GET /api/jira/projects

# Get epics for a project
GET /api/jira/epics?project=APT

# Get tickets for project/epic
GET /api/jira/tickets?project=APT&epic=APT-BREAKFIX&status=active

# Parse natural language SQL
POST /api/sql/parse-nl
Body: {"query": "How many open tickets in APT?"}

# Get Looker metrics
GET /api/looker/metrics

# Get Tableau dashboards
GET /api/tableau/dashboards
```

## 🛠️ Technical Implementation

### New Files Added
1. **orchestrator/nl_query.py** - Natural language to SQL processor
2. **web/static/smart.js** - Smart interface JavaScript
3. **Enhanced web/api/routes.py** - New API endpoints
4. **Enhanced web/static/run.html** - New smart UI
5. **Enhanced web/static/styles.css** - Smart interface styling

### Features
- Progressive disclosure (epics only show after project selected)
- Live data loading with async/await
- Visual feedback for all actions
- Error handling with user-friendly messages
- Responsive design for all screen sizes

## 🎯 Benefits

### For Users
- ✅ **No JQL knowledge required** - Just select from dropdowns
- ✅ **No SQL knowledge required** - Ask questions in plain English
- ✅ **Visual confirmation** - See ticket counts and previews before running
- ✅ **Faster workflow** - Point and click instead of typing
- ✅ **Fewer errors** - Can't type wrong syntax

### For Analysts
- ✅ **Self-service** - Non-technical users can run checks
- ✅ **Consistent queries** - System generates correct SQL every time
- ✅ **Audit trail** - All queries logged with parameters
- ✅ **Scalable** - Easy to add new projects/metrics

## 📝 Usage Examples

### Example 1: Monthly Breakfix Report
```
1. Select Project: APT
2. Select Epic: Breakfix
3. Ask: "Show me all 2024 monthly totals"
4. Select Dashboard: APT Breakfix Dashboard
5. Check Metrics: Ticket Volume, Resolution Time
6. Click: Run Smart Check
```

### Example 2: Quick December Check
```
1. Select Project: APT
2. Ask: "How many open tickets for December?"
3. Click: Parse Query (verify it's correct)
4. Click: Run Smart Check
```

### Example 3: Full Validation
```
1. Select: APT → Breakfix (see 52 active tickets)
2. Ask: "Count all APT tickets for 2024"
3. Select Dashboard: Quality Metrics
4. Check all Looker metrics
5. Run Smart Check
```

## 🔧 Customization

### Adding New Projects
Edit `web/api/routes.py`, find `get_jira_projects()`:
```python
projects = [
    {"key": "APT", "name": "AP Technology"},
    {"key": "YOUR_PROJECT", "name": "Your Project Name"}  # Add here
]
```

### Adding New Epics
Edit `web/api/routes.py`, find `get_jira_epics()`:
```python
epics = [
    {"key": "APT-BREAKFIX", "name": "Breakfix", "summary": "Break/Fix Issues"},
    {"key": "YOUR-EPIC", "name": "Your Epic", "summary": "Description"}  # Add here
]
```

### Adding New Looker Metrics
Edit `web/api/routes.py`, find `get_looker_metrics()`:
```python
metrics = [
    {"name": "revenue", "description": "Total Revenue", "type": "sum"},
    {"name": "your_metric", "description": "Your Metric", "type": "count"}  # Add here
]
```

## 🎓 Natural Language SQL Examples

The system understands:

**Time Periods:**
- "December" or "Dec" → December of current year
- "2024" → Entire year 2024
- "December 2024" → Specific month and year
- "2025 monthly" → All months in 2025

**Status:**
- "open tickets" → Open, In Progress, To Do
- "closed tickets" → Closed status
- "active tickets" → Open, In Progress, To Do

**Actions:**
- "How many" → COUNT query
- "Show me" or "List" → SELECT with details
- "monthly" or "by month" → GROUP BY month

**Projects:**
- "APT" or "AP Technology" → project = 'APT'

## 🌐 Live Demo

Visit: **http://localhost:8000/run**

The smart interface is now live and ready to use! No manual queries needed - just point, click, and ask questions in plain English.

---

**Note:** The server must be running for the smart interface to work. Start it with:
```bash
source venv/bin/activate
python web/run_server.py
```
