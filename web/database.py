"""Database management for web dashboard."""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from contextlib import contextmanager


class Database:
    """Manages SQLite database for check results."""
    
    def __init__(self, db_path: str = "data/orchestrator.db"):
        """Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def _init_database(self):
        """Initialize database schema."""
        schema_path = Path(__file__).parent / "schema.sql"
        
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        with self._get_connection() as conn:
            conn.executescript(schema_sql)
    
    def save_check_result(self, result: Dict[str, Any]) -> int:
        """Save consistency check result to database.
        
        Args:
            result: Check result dictionary
            
        Returns:
            Check ID
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Determine sources checked
            sources = []
            if result.get("jira_metrics"):
                sources.append("jira")
            if result.get("sql_metrics"):
                sources.append("sql")
            if result.get("tableau_snapshot"):
                sources.append("tableau")
            if result.get("looker_metrics"):
                sources.append("looker")
            
            # Insert check record
            cursor.execute("""
                INSERT INTO checks (
                    timestamp, status, sources_checked, inconsistencies_count,
                    jira_count, sql_count, tableau_available, looker_count
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                result.get("timestamp", datetime.now().isoformat()),
                "completed",
                json.dumps(sources),
                len(result.get("inconsistencies", [])),
                len(result.get("jira_metrics", [])),
                len(result.get("sql_metrics", [])),
                1 if result.get("tableau_snapshot") else 0,
                len(result.get("looker_metrics", []))
            ))
            
            check_id = cursor.lastrowid
            
            # Insert detailed results
            # Jira metrics
            for metric in result.get("jira_metrics", []):
                cursor.execute("""
                    INSERT INTO results (check_id, result_type, data)
                    VALUES (?, 'jira', ?)
                """, (check_id, json.dumps(metric)))
            
            # SQL metrics
            for metric in result.get("sql_metrics", []):
                cursor.execute("""
                    INSERT INTO results (check_id, result_type, data)
                    VALUES (?, 'sql', ?)
                """, (check_id, json.dumps(metric)))
            
            # Tableau snapshot
            if result.get("tableau_snapshot"):
                cursor.execute("""
                    INSERT INTO results (check_id, result_type, data)
                    VALUES (?, 'tableau', ?)
                """, (check_id, json.dumps(result["tableau_snapshot"])))
            
            # Looker metrics
            for metric in result.get("looker_metrics", []):
                cursor.execute("""
                    INSERT INTO results (check_id, result_type, data)
                    VALUES (?, 'looker', ?)
                """, (check_id, json.dumps(metric)))
            
            # Inconsistencies
            for inc in result.get("inconsistencies", []):
                cursor.execute("""
                    INSERT INTO results (check_id, result_type, data)
                    VALUES (?, 'inconsistency', ?)
                """, (check_id, json.dumps(inc)))
            
            return check_id
    
    def get_latest_check(self) -> Optional[Dict[str, Any]]:
        """Get the most recent check result.
        
        Returns:
            Check dictionary or None
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM checks
                ORDER BY timestamp DESC
                LIMIT 1
            """)
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
    
    def get_check_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get check history.
        
        Args:
            limit: Maximum number of checks to return
            
        Returns:
            List of check dictionaries
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM checks
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_check_details(self, check_id: int) -> Optional[Dict[str, Any]]:
        """Get detailed results for a specific check.
        
        Args:
            check_id: Check ID
            
        Returns:
            Dictionary with check and all related results
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Get check record
            cursor.execute("SELECT * FROM checks WHERE id = ?", (check_id,))
            check = cursor.fetchone()
            
            if not check:
                return None
            
            check_dict = dict(check)
            
            # Get all results
            cursor.execute("""
                SELECT result_type, data FROM results
                WHERE check_id = ?
            """, (check_id,))
            
            results = cursor.fetchall()
            
            # Organize results by type
            check_dict["jira_metrics"] = []
            check_dict["sql_metrics"] = []
            check_dict["looker_metrics"] = []
            check_dict["inconsistencies"] = []
            check_dict["tableau_snapshot"] = None
            
            for row in results:
                result_type = row["result_type"]
                data = json.loads(row["data"])
                
                if result_type == "jira":
                    check_dict["jira_metrics"].append(data)
                elif result_type == "sql":
                    check_dict["sql_metrics"].append(data)
                elif result_type == "looker":
                    check_dict["looker_metrics"].append(data)
                elif result_type == "tableau":
                    check_dict["tableau_snapshot"] = data
                elif result_type == "inconsistency":
                    check_dict["inconsistencies"].append(data)
            
            return check_dict
    
    def get_status_overview(self) -> Dict[str, Any]:
        """Get status overview with quality scores.
        
        Returns:
            Dictionary with status information
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Get summary
            cursor.execute("SELECT * FROM check_summary")
            row = cursor.fetchone()
            summary = dict(row) if row else {}
            
            # Get latest check
            latest = self.get_latest_check()
            
            # Calculate quality scores (100% - percentage of inconsistencies)
            quality_scores = {}
            if latest:
                sources = json.loads(latest.get("sources_checked", "[]"))
                total_items = (
                    latest.get("jira_count", 0) +
                    latest.get("sql_count", 0) +
                    latest.get("looker_count", 0)
                )
                
                if total_items > 0:
                    inconsistencies = latest.get("inconsistencies_count", 0)
                    quality_pct = max(0, 100 - (inconsistencies / total_items * 100))
                    
                    for source in sources:
                        quality_scores[source] = round(quality_pct, 1)
            
            return {
                "summary": summary,
                "latest_check": latest,
                "quality_scores": quality_scores
            }
    
    def delete_old_checks(self, days: int = 30) -> int:
        """Delete checks older than specified days.
        
        Args:
            days: Number of days to retain
            
        Returns:
            Number of checks deleted
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM checks
                WHERE timestamp < datetime('now', '-' || ? || ' days')
            """, (days,))
            return cursor.rowcount
