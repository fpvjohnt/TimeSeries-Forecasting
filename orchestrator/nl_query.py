"""Natural language to SQL query converter."""

import re
from datetime import datetime
from typing import Dict, Any, Optional


class NaturalLanguageQueryProcessor:
    """Convert natural language queries to SQL."""
    
    def __init__(self):
        self.month_map = {
            'january': '01', 'jan': '01',
            'february': '02', 'feb': '02',
            'march': '03', 'mar': '03',
            'april': '04', 'apr': '04',
            'may': '05',
            'june': '06', 'jun': '06',
            'july': '07', 'jul': '07',
            'august': '08', 'aug': '08',
            'september': '09', 'sep': '09', 'sept': '09',
            'october': '10', 'oct': '10',
            'november': '11', 'nov': '11',
            'december': '12', 'dec': '12'
        }
    
    def parse_query(self, nl_query: str) -> Dict[str, Any]:
        """Parse natural language query into structured components.
        
        Args:
            nl_query: Natural language query string
            
        Returns:
            Dictionary with parsed components and generated SQL
        """
        nl_query = nl_query.lower().strip()
        
        result = {
            "original_query": nl_query,
            "sql": None,
            "parameters": {},
            "description": None
        }
        
        # Extract assignment group
        assignment_group_match = re.search(r'\b(apt?|ap technology|aptech)\b', nl_query)
        if assignment_group_match:
            result["parameters"]["assignment_group"] = "AP Technology (APTech)"
        
        # Extract status
        if 'open' in nl_query or 'active' in nl_query:
            result["parameters"]["status"] = "open"
        elif 'canceled' in nl_query or 'cancelled' in nl_query:
            result["parameters"]["status"] = "canceled"
        elif 'closed' in nl_query:
            result["parameters"]["status"] = "closed"
        elif 'on hold' in nl_query or 'hold' in nl_query:
            result["parameters"]["status"] = "on_hold"
        elif 'new' in nl_query:
            result["parameters"]["status"] = "new"
        
        # Extract time period
        year_match = re.search(r'\b(20\d{2})\b', nl_query)
        if year_match:
            result["parameters"]["year"] = year_match.group(1)
        
        month_match = re.search(r'\b(' + '|'.join(self.month_map.keys()) + r')\b', nl_query)
        if month_match:
            month_name = month_match.group(1)
            result["parameters"]["month"] = self.month_map[month_name]
            result["parameters"]["month_name"] = month_name.capitalize()
        
        # Determine query type and generate SQL
        if 'how many' in nl_query or 'count' in nl_query:
            result["sql"] = self._generate_count_query(result["parameters"])
            result["description"] = "Count tickets"
        elif 'monthly' in nl_query or 'by month' in nl_query:
            result["sql"] = self._generate_monthly_query(result["parameters"])
            result["description"] = "Monthly breakdown"
        elif 'show me' in nl_query or 'list' in nl_query:
            result["sql"] = self._generate_list_query(result["parameters"])
            result["description"] = "List tickets"
        else:
            # Default to count query
            result["sql"] = self._generate_count_query(result["parameters"])
            result["description"] = "Count tickets"
        
        return result
    
    def _generate_count_query(self, params: Dict[str, Any]) -> str:
        """Generate a COUNT query based on parameters for ServiceNow."""
        conditions = []
        
        # Assignment Group filter (APTech)
        if params.get("assignment_group"):
            conditions.append(f"dv_assignment_group = '{params['assignment_group']}'")
        else:
            # Default to APTech if no assignment group specified
            conditions.append("dv_assignment_group = 'AP Technology (APTech)'")
        
        # Status filter
        date_field = "sys_created_on"
        if params.get("status"):
            if params["status"] == "closed":
                # "Closed" = tickets with closed_at date (matches Tableau logic)
                # Don't filter by state - Tableau includes all states with closed_at
                conditions.append("closed_at IS NOT NULL")
                date_field = "closed_at"
            elif params["status"] == "canceled":
                # State 7 = Canceled (most common "completed" state in APTech)
                conditions.append("state = '7'")
                date_field = "closed_at"
            elif params["status"] == "open":
                # States 1,2,3 = New, In Progress, On Hold
                conditions.append("state IN ('1', '2', '3')")
            elif params["status"] == "new":
                conditions.append("state = '1'")
            elif params["status"] == "on_hold":
                conditions.append("state = '3'")
            else:
                conditions.append(f"state = '{params['status']}'")
        
        # Date range filter
        if params.get("year") and params.get("month"):
            month_str = params['month'].zfill(2)
            conditions.append(
                f"{date_field} >= '{params['year']}-{month_str}-01' "
                f"AND {date_field} <= '{params['year']}-{month_str}-31 23:59:59'"
            )
        elif params.get("year"):
            conditions.append(
                f"{date_field} >= '{params['year']}-01-01' "
                f"AND {date_field} <= '{params['year']}-12-31 23:59:59'"
            )
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # For "closed" status, query incident table only (matches Tableau)
        # For other statuses, query both incident and sc_task tables
        if params.get("status") == "closed":
            return f"""
SELECT COUNT(*) as total_tickets
FROM incident
WHERE {where_clause}
"""
        else:
            return f"""
SELECT COUNT(*) as total_tickets FROM (
    SELECT number, state, dv_assignment_group, sys_created_on, closed_at FROM incident WHERE {where_clause}
    UNION ALL
    SELECT number, state, dv_assignment_group, sys_created_on, closed_at FROM sc_task WHERE {where_clause}
) AS combined_tickets
"""
    
    def _generate_monthly_query(self, params: Dict[str, Any]) -> str:
        """Generate a monthly breakdown query for ServiceNow."""
        conditions = []
        
        # Assignment Group filter
        if params.get("assignment_group"):
            conditions.append(f"dv_assignment_group = '{params['assignment_group']}'")
        else:
            # Default to APTech if no assignment group specified
            conditions.append("dv_assignment_group = 'AP Technology (APTech)'")
        
        # Status filter
        if params.get("status"):
            if params["status"] == "closed":
                conditions.append("state = '6'")
            elif params["status"] == "open":
                conditions.append("state IN ('1', '2', '3')")
            elif params["status"] == "canceled":
                conditions.append("state = '7'")
        
        year = params.get("year", datetime.now().year)
        conditions.append(
            f"sys_created_on >= '{year}-01-01' "
            f"AND sys_created_on <= '{year}-12-31 23:59:59'"
        )
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        return f"""
SELECT 
    SUBSTRING(sys_created_on, 1, 7) as month,
    COUNT(*) as ticket_count,
    CASE 
        WHEN state = '6' THEN 'Closed'
        WHEN state = '7' THEN 'Canceled'
        WHEN state = '1' THEN 'New'
        WHEN state = '2' THEN 'In Progress'
        WHEN state = '3' THEN 'On Hold'
        ELSE 'Other'
    END as status
FROM (
    SELECT number, state, dv_assignment_group, sys_created_on FROM incident WHERE {where_clause}
    UNION ALL
    SELECT number, state, dv_assignment_group, sys_created_on FROM sc_task WHERE {where_clause}
) AS combined_tickets
GROUP BY SUBSTRING(sys_created_on, 1, 7), state
ORDER BY month, status
"""
    
    def _generate_list_query(self, params: Dict[str, Any]) -> str:
        """Generate a query to list tickets from ServiceNow."""
        conditions = []
        
        # Assignment Group filter
        if params.get("assignment_group"):
            conditions.append(f"dv_assignment_group = '{params['assignment_group']}'")
        else:
            # Default to APTech if no assignment group specified
            conditions.append("dv_assignment_group = 'AP Technology (APTech)'")
        
        # Status filter
        date_field = "sys_created_on"
        if params.get("status"):
            if params["status"] == "closed":
                conditions.append("state = '6'")
                date_field = "closed_at"
            elif params["status"] == "open":
                conditions.append("state IN ('1', '2', '3')")
            elif params["status"] == "canceled":
                conditions.append("state = '7'")
        
        # Date range filter
        if params.get("year") and params.get("month"):
            month_str = params['month'].zfill(2)
            conditions.append(
                f"{date_field} >= '{params['year']}-{month_str}-01' "
                f"AND {date_field} <= '{params['year']}-{month_str}-31 23:59:59'"
            )
        elif params.get("year"):
            conditions.append(
                f"{date_field} >= '{params['year']}-01-01' "
                f"AND {date_field} <= '{params['year']}-12-31 23:59:59'"
            )
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        return f"""
SELECT 
    number,
    short_description,
    CASE 
        WHEN state = '6' THEN 'Closed'
        WHEN state = '7' THEN 'Canceled'
        WHEN state = '1' THEN 'New'
        WHEN state = '2' THEN 'In Progress'
        WHEN state = '3' THEN 'On Hold'
        ELSE 'Other'
    END as status,
    priority,
    dv_assignment_group,
    sys_created_on,
    closed_at,
    resolved_at
FROM (
    SELECT * FROM incident WHERE {where_clause}
    UNION ALL
    SELECT * FROM sc_task WHERE {where_clause}
) AS combined_tickets
ORDER BY sys_created_on DESC
LIMIT 100
"""


def test_nl_processor():
    """Test the natural language processor."""
    processor = NaturalLanguageQueryProcessor()
    
    test_queries = [
        "How many open tickets in APT for December",
        "Show me all 2025 monthly",
        "Count tickets in AP Technology for 2024",
        "List open tickets for APT in January 2025"
    ]
    
    print("Natural Language Query Processor - Test Results\n")
    for query in test_queries:
        result = processor.parse_query(query)
        print(f"Query: {query}")
        print(f"SQL: {result['sql'][:100]}...")
        print(f"Params: {result['parameters']}\n")


if __name__ == "__main__":
    test_nl_processor()
