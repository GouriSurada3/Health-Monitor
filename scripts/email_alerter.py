import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import pytz


class EmailAlerter:
    """Handle email alerts for service failures"""
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.email_config = config['email']
    
    def send_alert(self, failed_services, incident_verification_failed=False):
        """Send email alert for failed services"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = self.email_config['alert_subject']
            msg['From'] = self.email_config['sender_email']
            msg['To'] = ', '.join(self.email_config['recipients'])
            
            # Create email body
            html_body = self._create_html_body(failed_services, incident_verification_failed)
            text_body = self._create_text_body(failed_services, incident_verification_failed)
            
            # Attach both plain text and HTML versions
            part1 = MIMEText(text_body, 'plain')
            part2 = MIMEText(html_body, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port']) as server:
                server.starttls()
                server.login(self.email_config['sender_email'], self.email_config['sender_password'])
                server.send_message(msg)
            
            self.logger.log_email_alert(self.email_config['recipients'], 'SENT')
            return True
            
        except Exception as e:
            self.logger.log_email_alert(self.email_config['recipients'], 'FAILED', str(e))
            return False
    
    def _create_html_body(self, failed_services, incident_verification_failed):
        """Create HTML email body"""
        # Get current time in IST (India Standard Time)
        ist = pytz.timezone('Asia/Kolkata')
        timestamp = datetime.now(ist).strftime('%Y-%m-%d %H:%M:%S IST')
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .header {{ background-color: #d32f2f; color: white; padding: 20px; }}
                .content {{ padding: 20px; }}
                .service-table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
                .service-table th {{ background-color: #f44336; color: white; padding: 10px; text-align: left; }}
                .service-table td {{ border: 1px solid #ddd; padding: 10px; }}
                .service-table tr:nth-child(even) {{ background-color: #f2f2f2; }}
                .warning {{ background-color: #fff3cd; border: 1px solid #ffc107; padding: 15px; margin-top: 20px; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>⚠️ Health Monitor Alert</h1>
                <p>Alert Time: {timestamp}</p>
            </div>
            <div class="content">
                <h2>Service Status Report</h2>
                <p><strong>Alert Reason:</strong> One or more services are down or not responding.</p>
        """
        
        if failed_services:
            html += """
                <table class="service-table">
                    <tr>
                        <th>Service Name</th>
                        <th>Status</th>
                        <th>Error Details</th>
                        <th>Response Time</th>
                    </tr>
            """
            
            for service in failed_services:
                html += f"""
                    <tr>
                        <td>{service['name']}</td>
                        <td style="color: red; font-weight: bold;">{service['status']}</td>
                        <td>{service.get('error', 'N/A')}</td>
                        <td>{service.get('response_time', 'N/A')}</td>
                    </tr>
                """
            
            html += "</table>"
        
        if incident_verification_failed:
            html += """
                <div class="warning">
                    <h3>⚠️ Incident API Verification Failed</h3>
                    <p>The incident creation API is not functioning properly. Ingestion verification failed.</p>
                </div>
            """
        
        html += """
                <div class="footer">
                    <p>This is an automated alert from the Health Monitor System.</p>
                    <p>Please investigate and resolve the issues as soon as possible.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _create_text_body(self, failed_services, incident_verification_failed):
        """Create plain text email body"""
        # Get current time in IST (India Standard Time)
        ist = pytz.timezone('Asia/Kolkata')
        timestamp = datetime.now(ist).strftime('%Y-%m-%d %H:%M:%S IST')
        
        text = f"""
HEALTH MONITOR ALERT
====================

Alert Time: {timestamp}

SERVICE STATUS REPORT
---------------------

The following services are down or not responding:

"""
        
        for service in failed_services:
            text += f"""
Service: {service['name']}
Status: {service['status']}
Error: {service.get('error', 'N/A')}
Response Time: {service.get('response_time', 'N/A')}
---
"""
        
        if incident_verification_failed:
            text += """

WARNING: INCIDENT API VERIFICATION FAILED
------------------------------------------
The incident creation API is not functioning properly.
Ingestion verification failed.

"""
        
        text += """
This is an automated alert from the Health Monitor System.
Please investigate and resolve the issues as soon as possible.
"""
        
        return text

# Made with Bob
