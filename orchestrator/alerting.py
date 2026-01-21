"""Alerting functionality for consistency check results."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List, Optional
import requests


class SlackAlerter:
    """Send alerts to Slack via webhook."""
    
    def __init__(self, webhook_url: str):
        """Initialize Slack alerter.
        
        Args:
            webhook_url: Slack webhook URL
        """
        self.webhook_url = webhook_url
    
    def send_alert(self, result: Dict[str, Any], threshold: int = 1) -> bool:
        """Send alert to Slack if inconsistencies exceed threshold.
        
        Args:
            result: Consistency check result dictionary
            threshold: Minimum number of inconsistencies to trigger alert
            
        Returns:
            True if alert was sent successfully
        """
        inconsistencies = result.get("inconsistencies", [])
        
        if len(inconsistencies) < threshold:
            return False
        
        # Build Slack message
        blocks = [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": "⚠️ Data Consistency Alert"
                }
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*{len(inconsistencies)} inconsistencies detected* in consistency check."
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*Timestamp:*\n{result.get('timestamp', 'N/A')}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*Jira Tickets:*\n{len(result.get('jira_metrics', []))}"
                    }
                ]
            },
            {
                "type": "divider"
            }
        ]
        
        # Add inconsistency details
        for inc in inconsistencies[:5]:  # Limit to first 5
            severity = inc.get("severity", "unknown").upper()
            emoji = {
                "CRITICAL": "🔴",
                "HIGH": "🟠",
                "MEDIUM": "🟡",
                "LOW": "🟢"
            }.get(severity, "⚪")
            
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"{emoji} *{severity}* - {inc.get('status', 'Unknown')}\n"
                            f"Jira: {inc.get('jira_count', 0)} | Expected: {inc.get('expected_count', 0)} | "
                            f"Diff: {inc.get('difference', 0):+d}"
                }
            })
        
        if len(inconsistencies) > 5:
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"_...and {len(inconsistencies) - 5} more inconsistencies_"
                }
            })
        
        payload = {
            "blocks": blocks
        }
        
        try:
            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()
            print(f"✅ Slack alert sent successfully")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Failed to send Slack alert: {e}")
            return False


class EmailAlerter:
    """Send alerts via email."""
    
    def __init__(self, smtp_host: str, smtp_port: int, smtp_user: str, 
                 smtp_password: str, from_email: str, to_emails: List[str]):
        """Initialize email alerter.
        
        Args:
            smtp_host: SMTP server host
            smtp_port: SMTP server port
            smtp_user: SMTP username
            smtp_password: SMTP password
            from_email: Sender email address
            to_emails: List of recipient email addresses
        """
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email
        self.to_emails = to_emails
    
    def send_alert(self, result: Dict[str, Any], threshold: int = 1) -> bool:
        """Send alert via email if inconsistencies exceed threshold.
        
        Args:
            result: Consistency check result dictionary
            threshold: Minimum number of inconsistencies to trigger alert
            
        Returns:
            True if alert was sent successfully
        """
        inconsistencies = result.get("inconsistencies", [])
        
        if len(inconsistencies) < threshold:
            return False
        
        # Build email
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"⚠️ Data Consistency Alert - {len(inconsistencies)} Issues Detected"
        msg['From'] = self.from_email
        msg['To'] = ', '.join(self.to_emails)
        
        # Build HTML content
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .header {{ background-color: #ff6b6b; color: white; padding: 20px; }}
                .summary {{ background-color: #f8f9fa; padding: 15px; margin: 20px 0; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th {{ background-color: #4472C4; color: white; padding: 10px; text-align: left; }}
                td {{ padding: 10px; border-bottom: 1px solid #ddd; }}
                .critical {{ background-color: #ffebee; }}
                .high {{ background-color: #fff3e0; }}
                .medium {{ background-color: #fffde7; }}
                .low {{ background-color: #e8f5e9; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>⚠️ Data Consistency Alert</h1>
            </div>
            <div class="summary">
                <p><strong>Timestamp:</strong> {result.get('timestamp', 'N/A')}</p>
                <p><strong>Inconsistencies Detected:</strong> {len(inconsistencies)}</p>
                <p><strong>Jira Tickets Retrieved:</strong> {len(result.get('jira_metrics', []))}</p>
            </div>
            <h2>Inconsistencies</h2>
            <table>
                <tr>
                    <th>Severity</th>
                    <th>Status</th>
                    <th>Jira Count</th>
                    <th>Expected Count</th>
                    <th>Difference</th>
                </tr>
        """
        
        for inc in inconsistencies:
            severity = inc.get("severity", "unknown").lower()
            html += f"""
                <tr class="{severity}">
                    <td>{inc.get('severity', 'Unknown').upper()}</td>
                    <td>{inc.get('status', 'Unknown')}</td>
                    <td>{inc.get('jira_count', 0)}</td>
                    <td>{inc.get('expected_count', 0)}</td>
                    <td>{inc.get('difference', 0):+d}</td>
                </tr>
            """
        
        html += """
            </table>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html, 'html'))
        
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            print(f"✅ Email alert sent to {', '.join(self.to_emails)}")
            return True
        except Exception as e:
            print(f"❌ Failed to send email alert: {e}")
            return False


def create_alerter(alert_type: str, config: Dict[str, Any]) -> Optional[Any]:
    """Factory function to create appropriate alerter.
    
    Args:
        alert_type: Type of alerter ('slack', 'email', or 'both')
        config: Configuration dictionary
        
    Returns:
        Alerter instance or list of alerters
    """
    alerters = []
    
    if alert_type in ['slack', 'both']:
        webhook_url = config.get('slack_webhook_url')
        if webhook_url:
            alerters.append(SlackAlerter(webhook_url))
        else:
            print("⚠️ Slack webhook URL not configured")
    
    if alert_type in ['email', 'both']:
        email_config = config.get('email_config', {})
        required_fields = ['smtp_host', 'smtp_port', 'smtp_user', 'smtp_password', 'from_email', 'to_emails']
        
        if all(email_config.get(field) for field in required_fields):
            alerters.append(EmailAlerter(
                smtp_host=email_config['smtp_host'],
                smtp_port=email_config['smtp_port'],
                smtp_user=email_config['smtp_user'],
                smtp_password=email_config['smtp_password'],
                from_email=email_config['from_email'],
                to_emails=email_config['to_emails']
            ))
        else:
            print("⚠️ Email configuration incomplete")
    
    return alerters if alerters else None
