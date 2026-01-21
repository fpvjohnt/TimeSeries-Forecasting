# ServiceNow Incident Query Examples

This guide provides real-world query examples for analyzing incident data.

## Basic Usage

```bash
python3 query.py sql "YOUR_SQL_QUERY_HERE"
```

---

## Common Queries

### Current Status

#### Total Open Tickets
```bash
python3 query.py sql "SELECT COUNT(*) as open_tickets FROM incident WHERE state < 3"
```

#### Total Closed Tickets
```bash
python3 query.py sql "SELECT COUNT(*) as closed_tickets FROM incident WHERE state = 6"
```

#### All Tickets
```bash
python3 query.py sql "SELECT COUNT(*) as total FROM incident"
```

---

## Time-Based Analysis

### Tickets Created by Month

#### January 2025 vs January 2026
```bash
# January 2025
python3 query.py sql "SELECT COUNT(*) as jan_2025 FROM incident WHERE opened_at >= '2025-01-01' AND opened_at < '2025-02-01'"

# January 2026
python3 query.py sql "SELECT COUNT(*) as jan_2026 FROM incident WHERE opened_at >= '2026-01-01' AND opened_at < '2026-02-01'"
```

**Alternative using sys_created_on:**
```bash
# January 2025
python3 query.py sql "SELECT COUNT(*) as jan_2025 FROM incident WHERE sys_created_on >= '2025-01-01' AND sys_created_on < '2025-02-01'"

# January 2026
python3 query.py sql "SELECT COUNT(*) as jan_2026 FROM incident WHERE sys_created_on >= '2026-01-01' AND sys_created_on < '2026-02-01'"
```

### Monthly Closed Tickets for 2025

```bash
# January 2025
python3 query.py sql "SELECT COUNT(*) as jan FROM incident WHERE state = 6 AND closed_at >= '2025-01-01' AND closed_at < '2025-02-01'"

# February 2025
python3 query.py sql "SELECT COUNT(*) as feb FROM incident WHERE state = 6 AND closed_at >= '2025-02-01' AND closed_at < '2025-03-01'"

# March 2025
python3 query.py sql "SELECT COUNT(*) as mar FROM incident WHERE state = 6 AND closed_at >= '2025-03-01' AND closed_at < '2025-04-01'"

# April 2025
python3 query.py sql "SELECT COUNT(*) as apr FROM incident WHERE state = 6 AND closed_at >= '2025-04-01' AND closed_at < '2025-05-01'"

# May 2025
python3 query.py sql "SELECT COUNT(*) as may FROM incident WHERE state = 6 AND closed_at >= '2025-05-01' AND closed_at < '2025-06-01'"

# June 2025
python3 query.py sql "SELECT COUNT(*) as jun FROM incident WHERE state = 6 AND closed_at >= '2025-06-01' AND closed_at < '2025-07-01'"

# July 2025
python3 query.py sql "SELECT COUNT(*) as jul FROM incident WHERE state = 6 AND closed_at >= '2025-07-01' AND closed_at < '2025-08-01'"

# August 2025
python3 query.py sql "SELECT COUNT(*) as aug FROM incident WHERE state = 6 AND closed_at >= '2025-08-01' AND closed_at < '2025-09-01'"

# September 2025
python3 query.py sql "SELECT COUNT(*) as sep FROM incident WHERE state = 6 AND closed_at >= '2025-09-01' AND closed_at < '2025-10-01'"

# October 2025
python3 query.py sql "SELECT COUNT(*) as oct FROM incident WHERE state = 6 AND closed_at >= '2025-10-01' AND closed_at < '2025-11-01'"

# November 2025
python3 query.py sql "SELECT COUNT(*) as nov FROM incident WHERE state = 6 AND closed_at >= '2025-11-01' AND closed_at < '2025-12-01'"

# December 2025
python3 query.py sql "SELECT COUNT(*) as dec FROM incident WHERE state = 6 AND closed_at >= '2025-12-01' AND closed_at < '2026-01-01'"
```

### All 2025 Closed Tickets
```bash
python3 query.py sql "SELECT COUNT(*) as closed_2025 FROM incident WHERE state = 6 AND closed_at >= '2025-01-01' AND closed_at < '2026-01-01'"
```

---

## SLA Analysis (3-Day Target)

### Tickets Closed Within 3 Days

#### Current Month (January 2026)
```bash
# Tickets closed within 3 days in January 2026
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2026-01-01' AND closed_at < '2026-02-01' AND DATEDIFF(closed_at, opened_at) <= 3"

# All tickets closed in January 2026
python3 query.py sql "SELECT COUNT(*) as total_closed FROM incident WHERE state = 6 AND closed_at >= '2026-01-01' AND closed_at < '2026-02-01'"
```

#### Monthly SLA Compliance for 2025

**January 2025:**
```bash
# Within SLA
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-01-01' AND closed_at < '2025-02-01' AND DATEDIFF(closed_at, opened_at) <= 3"

# Total closed
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-01-01' AND closed_at < '2025-02-01'"
```

**February 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-02-01' AND closed_at < '2025-03-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-02-01' AND closed_at < '2025-03-01'"
```

**March 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-03-01' AND closed_at < '2025-04-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-03-01' AND closed_at < '2025-04-01'"
```

**April 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-04-01' AND closed_at < '2025-05-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-04-01' AND closed_at < '2025-05-01'"
```

**May 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-05-01' AND closed_at < '2025-06-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-05-01' AND closed_at < '2025-06-01'"
```

**June 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-06-01' AND closed_at < '2025-07-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-06-01' AND closed_at < '2025-07-01'"
```

**July 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-07-01' AND closed_at < '2025-08-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-07-01' AND closed_at < '2025-08-01'"
```

**August 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-08-01' AND closed_at < '2025-09-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-08-01' AND closed_at < '2025-09-01'"
```

**September 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-09-01' AND closed_at < '2025-10-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-09-01' AND closed_at < '2025-10-01'"
```

**October 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-10-01' AND closed_at < '2025-11-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-10-01' AND closed_at < '2025-11-01'"
```

**November 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-11-01' AND closed_at < '2025-12-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-11-01' AND closed_at < '2025-12-01'"
```

**December 2025:**
```bash
python3 query.py sql "SELECT COUNT(*) as within_sla FROM incident WHERE state = 6 AND closed_at >= '2025-12-01' AND closed_at < '2026-01-01' AND DATEDIFF(closed_at, opened_at) <= 3"
python3 query.py sql "SELECT COUNT(*) as total FROM incident WHERE state = 6 AND closed_at >= '2025-12-01' AND closed_at < '2026-01-01'"
```

### Calculate SLA Percentage
To get SLA compliance percentage, divide within_sla by total and multiply by 100:
```
SLA % = (within_sla / total) * 100
```

---

## Priority-Based Queries

### High Priority Open Tickets
```bash
python3 query.py sql "SELECT COUNT(*) as high_priority FROM incident WHERE state < 3 AND priority = 1"
```

### All Priorities Count
```bash
# Priority 1 (Critical)
python3 query.py sql "SELECT COUNT(*) as p1 FROM incident WHERE priority = 1"

# Priority 2 (High)
python3 query.py sql "SELECT COUNT(*) as p2 FROM incident WHERE priority = 2"

# Priority 3 (Moderate)
python3 query.py sql "SELECT COUNT(*) as p3 FROM incident WHERE priority = 3"

# Priority 4 (Low)
python3 query.py sql "SELECT COUNT(*) as p4 FROM incident WHERE priority = 4"
```

---

## Date Field Reference

Common ServiceNow date fields:
- `opened_at` - When ticket was opened
- `closed_at` - When ticket was closed
- `sys_created_on` - System creation timestamp
- `sys_updated_on` - Last update timestamp
- `resolved_at` - When ticket was resolved

**Note:** Field names may vary. If a query fails, try alternate field names:
- `opened_at` → `sys_created_on` or `created`
- `closed_at` → `resolved_at` or `closed`

---

## State Reference

ServiceNow incident states (numeric):
- `1` = New
- `2` = In Progress / Active / Assigned
- `3` = On Hold / Pending
- `6` = Resolved
- `7` = Closed
- `8` = Canceled

**Open tickets:** `state < 3` (New or In Progress)
**Closed tickets:** `state = 6` or `state = 7`

---

## Advanced Examples

### Tickets by Age (Open for more than 7 days)
```bash
python3 query.py sql "SELECT COUNT(*) as old_tickets FROM incident WHERE state < 3 AND DATEDIFF(NOW(), opened_at) > 7"
```

### Tickets Opened vs Closed This Month
```bash
# Opened in January 2026
python3 query.py sql "SELECT COUNT(*) as opened FROM incident WHERE opened_at >= '2026-01-01' AND opened_at < '2026-02-01'"

# Closed in January 2026
python3 query.py sql "SELECT COUNT(*) as closed FROM incident WHERE closed_at >= '2026-01-01' AND closed_at < '2026-02-01'"
```

### Year-over-Year Comparison
```bash
# 2025 Total
python3 query.py sql "SELECT COUNT(*) as total_2025 FROM incident WHERE opened_at >= '2025-01-01' AND opened_at < '2026-01-01'"

# 2024 Total
python3 query.py sql "SELECT COUNT(*) as total_2024 FROM incident WHERE opened_at >= '2024-01-01' AND opened_at < '2025-01-01'"
```

---

## Troubleshooting

### Query Returns Error 500
The SQL MCP server has limitations:
- Cannot use `SELECT *` (list specific columns or use `COUNT(*)`)
- Complex joins may not work
- Some SQL functions might not be supported

**Try:**
1. Simplify the query
2. Use `COUNT(*)` instead of selecting multiple columns
3. Remove `LIKE` operators if query fails
4. Use numeric values instead of strings for state/priority

### Field Name Errors
If a date field doesn't work, try alternatives:
```bash
# If this fails:
python3 query.py sql "SELECT COUNT(*) FROM incident WHERE opened_at >= '2025-01-01'"

# Try this:
python3 query.py sql "SELECT COUNT(*) FROM incident WHERE sys_created_on >= '2025-01-01'"
```

### Testing Queries
Always test with a simple count first:
```bash
# Test if table/field exists
python3 query.py sql "SELECT COUNT(*) as test FROM incident WHERE state = 6"
```

---

## Quick Reference Card

```bash
# Basic counts
python3 query.py sql "SELECT COUNT(*) as count FROM incident"
python3 query.py sql "SELECT COUNT(*) as open FROM incident WHERE state < 3"
python3 query.py sql "SELECT COUNT(*) as closed FROM incident WHERE state = 6"

# This month (January 2026)
python3 query.py sql "SELECT COUNT(*) as this_month FROM incident WHERE opened_at >= '2026-01-01'"

# Last month (December 2025)
python3 query.py sql "SELECT COUNT(*) as last_month FROM incident WHERE opened_at >= '2025-12-01' AND opened_at < '2026-01-01'"

# 3-day SLA compliance
python3 query.py sql "SELECT COUNT(*) as met_sla FROM incident WHERE state = 6 AND DATEDIFF(closed_at, opened_at) <= 3"
```
