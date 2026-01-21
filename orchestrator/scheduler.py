"""Scheduling functionality for automated consistency checks."""

import schedule
import time
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from .workflows import WorkflowRunner
from .alerting import create_alerter
from .config import config


class CheckScheduler:
    """Manages scheduled consistency checks."""
    
    def __init__(self, data_dir: str = "data"):
        """Initialize scheduler.
        
        Args:
            data_dir: Directory to store check results
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.runner = WorkflowRunner()
        self.last_check_file = self.data_dir / "last_check.json"
    
    def run_scheduled_check(self, params: Optional[Dict[str, Any]] = None,
                           alert_type: Optional[str] = None,
                           alert_on_mismatch: bool = True,
                           save_results: bool = True) -> Dict[str, Any]:
        """Run a consistency check with optional alerting.
        
        Args:
            params: Parameters for consistency check
            alert_type: Type of alert to send ('slack', 'email', 'both', or None)
            alert_on_mismatch: Only alert if inconsistencies found
            save_results: Save results to disk
            
        Returns:
            Check result dictionary
        """
        print(f"\n{'='*80}")
        print(f"Running scheduled consistency check at {datetime.now().isoformat()}")
        print(f"{'='*80}\n")
        
        # Run check
        result = self.runner.consistency_check_workflow(params or {})
        
        # Save results if requested
        if save_results:
            self._save_result(result)
        
        # Send alerts if configured
        if alert_type:
            inconsistencies = result.get("inconsistencies", [])
            
            # Check if we should alert
            should_alert = True
            if alert_on_mismatch and len(inconsistencies) == 0:
                should_alert = False
                print("✅ No inconsistencies detected - skipping alert")
            
            if should_alert:
                alert_config = {
                    'slack_webhook_url': config.slack_webhook_url,
                    'email_config': {
                        'smtp_host': config.smtp_host,
                        'smtp_port': config.smtp_port,
                        'smtp_user': config.smtp_user,
                        'smtp_password': config.smtp_password,
                        'from_email': config.email_from,
                        'to_emails': config.email_to.split(',') if config.email_to else []
                    }
                }
                alerters = create_alerter(alert_type, alert_config)
                if alerters:
                    for alerter in alerters:
                        alerter.send_alert(result, threshold=config.alert_threshold)
        
        print(f"\n{'='*80}")
        print(f"Check completed - {len(result.get('inconsistencies', []))} inconsistencies found")
        print(f"{'='*80}\n")
        
        return result
    
    def _save_result(self, result: Dict[str, Any]) -> None:
        """Save check result to disk.
        
        Args:
            result: Check result dictionary
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = self.data_dir / f"check_{timestamp}.json"
        
        with open(result_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        # Update last check pointer
        with open(self.last_check_file, 'w') as f:
            json.dump({
                'timestamp': result.get('timestamp'),
                'file': str(result_file),
                'inconsistencies_count': len(result.get('inconsistencies', []))
            }, f, indent=2)
        
        print(f"📁 Results saved to: {result_file}")
    
    def schedule_interval(self, interval_hours: int, params: Optional[Dict[str, Any]] = None,
                         alert_type: Optional[str] = None, alert_on_mismatch: bool = True):
        """Schedule checks at regular intervals.
        
        Args:
            interval_hours: Hours between checks
            params: Parameters for consistency check
            alert_type: Type of alert to send
            alert_on_mismatch: Only alert if inconsistencies found
        """
        # Schedule the job
        schedule.every(interval_hours).hours.do(
            self.run_scheduled_check,
            params=params,
            alert_type=alert_type,
            alert_on_mismatch=alert_on_mismatch
        )
        
        print(f"✅ Scheduled consistency checks every {interval_hours} hours")
        print(f"   Alert type: {alert_type or 'None'}")
        print(f"   Alert on mismatch only: {alert_on_mismatch}")
        print(f"   Results directory: {self.data_dir.absolute()}")
        print(f"\nPress Ctrl+C to stop scheduler\n")
        
        # Run first check immediately
        self.run_scheduled_check(params, alert_type, alert_on_mismatch)
        
        # Keep running
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            print("\n\n⚠️  Scheduler stopped by user")
    
    def schedule_cron(self, cron_expression: str, params: Optional[Dict[str, Any]] = None,
                      alert_type: Optional[str] = None, alert_on_mismatch: bool = True) -> str:
        """Generate crontab entry for scheduled checks.
        
        Args:
            cron_expression: Cron schedule expression (e.g., "0 */6 * * *" for every 6 hours)
            params: Parameters for consistency check
            alert_type: Type of alert to send
            alert_on_mismatch: Only alert if inconsistencies found
            
        Returns:
            Crontab entry string
        """
        # Build command
        cmd = "python -m orchestrator.main run_consistency_check"
        
        if params:
            if params.get("jql"):
                cmd += f' --jql "{params["jql"]}"'
            if params.get("sql_query"):
                cmd += f' --sql "{params["sql_query"]}"'
            if params.get("tableau_dashboard"):
                cmd += f' --dashboard "{params["tableau_dashboard"]}"'
            if params.get("looker_metrics"):
                metrics = ','.join(params["looker_metrics"])
                cmd += f' --looker-metrics "{metrics}"'
        
        if alert_type:
            cmd += f' --alert {alert_type}'
        
        cmd += " >> /var/log/orchestrator.log 2>&1"
        
        crontab_entry = f"{cron_expression} cd {os.getcwd()} && {cmd}"
        
        print(f"\n📋 Crontab entry:\n")
        print(f"    {crontab_entry}\n")
        print(f"\nTo add this to your crontab:")
        print(f"    1. Run: crontab -e")
        print(f"    2. Add the above line")
        print(f"    3. Save and exit\n")
        
        return crontab_entry
