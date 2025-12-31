#!/usr/bin/env python3
"""
Health Monitor - Main Script
Monitors service health endpoints, verifies incident API, and sends alerts
"""

import json
import sys
import os
from datetime import datetime

# Add the scripts directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from logger import HealthMonitorLogger
from health_checker import HealthChecker
from incident_verifier import IncidentVerifier
from email_alerter import EmailAlerter


class HealthMonitor:
    """Main health monitoring orchestrator"""
    
    def __init__(self, config_path):
        self.config = self._load_config(config_path)
        self.logger = HealthMonitorLogger(self.config)
        self.health_checker = HealthChecker(self.config, self.logger)
        self.incident_verifier = IncidentVerifier(self.config, self.logger)
        self.email_alerter = EmailAlerter(self.config, self.logger)
    
    def _load_config(self, config_path):
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Configuration file not found at {config_path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in configuration file: {e}")
            sys.exit(1)
    
    def run(self):
        """Execute the health monitoring workflow"""
        self.logger.log_info("=" * 80)
        self.logger.log_info(f"Health Monitor Started - {datetime.now().isoformat()}")
        self.logger.log_info("=" * 80)
        
        try:
            # Step 1: Check all service health endpoints
            self.logger.log_info("Step 1: Checking health endpoints...")
            all_results, failed_services = self.health_checker.check_all_services()
            
            self.logger.log_info(
                f"Health check complete. Total services: {len(all_results)}, "
                f"Failed: {len(failed_services)}"
            )
            
            # Step 2: Verify incident API
            self.logger.log_info("Step 2: Verifying incident API...")
            incident_api_ok = self.incident_verifier.verify_incident_api()
            
            if incident_api_ok:
                self.logger.log_info("Incident API verification: PASSED")
            else:
                self.logger.log_error("Incident API verification: FAILED")
            
            # Step 3: Handle failures and send alerts
            if failed_services or not incident_api_ok:
                self.logger.log_warning("Issues detected. Processing alerts...")
                
                # Create incident for failed services
                if failed_services:
                    self.logger.log_info("Creating incident for failed services...")
                    self.incident_verifier.create_real_incident(failed_services)
                
                # Send email alert
                self.logger.log_info("Sending email alerts...")
                alert_sent = self.email_alerter.send_alert(
                    failed_services,
                    incident_verification_failed=not incident_api_ok
                )
                
                if alert_sent:
                    self.logger.log_info("Email alerts sent successfully")
                else:
                    self.logger.log_error("Failed to send email alerts")
            else:
                self.logger.log_info("All systems operational. No alerts needed.")
            
            # Step 4: Summary
            self._print_summary(all_results, failed_services, incident_api_ok)
            
            self.logger.log_info("=" * 80)
            self.logger.log_info(f"Health Monitor Completed - {datetime.now().isoformat()}")
            self.logger.log_info("=" * 80)
            
            # Return exit code based on results
            return 0 if not failed_services and incident_api_ok else 1
            
        except Exception as e:
            self.logger.log_error(f"Critical error in health monitor: {str(e)}", e)
            return 2
    
    def _print_summary(self, all_results, failed_services, incident_api_ok):
        """Print summary of monitoring results"""
        self.logger.log_info("\n" + "=" * 80)
        self.logger.log_info("MONITORING SUMMARY")
        self.logger.log_info("=" * 80)
        
        # Service health summary by category
        self.logger.log_info(f"\nTotal Microservices Checked: {len(all_results)}")
        
        # Group services by category
        categories = {}
        for result in all_results:
            category = result.get('category', 'general')
            if category not in categories:
                categories[category] = {'up': [], 'down': []}
            
            if result['status'] == 'UP':
                categories[category]['up'].append(result)
            else:
                categories[category]['down'].append(result)
        
        # Display by category
        for category, services in categories.items():
            self.logger.log_info(f"\n{category.upper().replace('_', ' ')}:")
            self.logger.log_info(f"  UP: {len(services['up'])}, DOWN: {len(services['down'])}")
            
            # Show failed services in this category
            if services['down']:
                for service in services['down']:
                    critical_marker = " [CRITICAL]" if service.get('is_critical', False) else ""
                    self.logger.log_info(
                        f"    ✗ {service['name']}{critical_marker}: {service.get('error', 'DOWN')} "
                        f"(HTTP {service.get('http_status', 'N/A')})"
                    )
        
        # Show all UP services (condensed)
        up_services = [s for s in all_results if s['status'] == 'UP']
        if up_services:
            self.logger.log_info(f"\nOperational Services ({len(up_services)}):")
            service_names = [f"{s['name']} ({s.get('response_time', 'N/A')})" for s in up_services]
            # Display in chunks of 3 per line
            for i in range(0, len(service_names), 3):
                chunk = service_names[i:i+3]
                self.logger.log_info(f"  ✓ {', '.join(chunk)}")
        
        # Critical services status
        critical_services = [s for s in all_results if s.get('is_critical', False)]
        critical_down = [s for s in critical_services if s['status'] == 'DOWN']
        if critical_services:
            self.logger.log_info(f"\nCritical Services: {len(critical_services) - len(critical_down)}/{len(critical_services)} UP")
            if critical_down:
                self.logger.log_error(f"  ⚠ {len(critical_down)} CRITICAL SERVICE(S) DOWN!")
        
        # Incident API status
        api_symbol = "✓" if incident_api_ok else "✗"
        self.logger.log_info(f"\nIncident API Status:")
        self.logger.log_info(
            f"  {api_symbol} Incident API: {'OPERATIONAL' if incident_api_ok else 'FAILED'}"
        )
        
        # Overall status
        overall_ok = not failed_services and incident_api_ok
        critical_failures = len([s for s in failed_services if s.get('is_critical', False)])
        
        if overall_ok:
            self.logger.log_info(f"\n{'='*80}")
            self.logger.log_info("✓ ALL SYSTEMS OPERATIONAL")
        else:
            self.logger.log_info(f"\n{'='*80}")
            self.logger.log_error(f"✗ ISSUES DETECTED: {len(failed_services)} service(s) down")
            if critical_failures > 0:
                self.logger.log_error(f"⚠ {critical_failures} CRITICAL service(s) affected!")
        
        self.logger.log_info("=" * 80 + "\n")


def main():
    """Main entry point"""
    # Determine config path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(os.path.dirname(script_dir), 'config', 'config.json')
    
    # Check if custom config path provided
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
    
    # Run monitor
    monitor = HealthMonitor(config_path)
    exit_code = monitor.run()
    sys.exit(exit_code)


if __name__ == '__main__':
    main()

# Made with Bob
