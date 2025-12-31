#!/usr/bin/env python3
"""
Test script for Health Monitor
Creates mock services to test the monitoring system
"""

import json
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import time


class MockHealthHandler(BaseHTTPRequestHandler):
    """Mock health endpoint handler"""
    
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'status': 'healthy', 'timestamp': time.time()}
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress default logging
        pass


class MockIncidentHandler(BaseHTTPRequestHandler):
    """Mock incident API handler"""
    
    incidents = {}
    
    def do_POST(self):
        if self.path == '/api/incidents':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            incident = json.loads(post_data.decode())
            
            # Store incident
            incident_id = incident.get('incident_id')
            MockIncidentHandler.incidents[incident_id] = {
                'data': incident,
                'ingested': True
            }
            
            self.send_response(201)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'success': True, 'incident_id': incident_id}
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_GET(self):
        if self.path.startswith('/api/incidents/verify/'):
            incident_id = self.path.split('/')[-1]
            
            if incident_id in MockIncidentHandler.incidents:
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                response = {
                    'exists': True,
                    'ingested': MockIncidentHandler.incidents[incident_id]['ingested']
                }
                self.wfile.write(json.dumps(response).encode())
            else:
                self.send_response(404)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                response = {'exists': False, 'ingested': False}
                self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress default logging
        pass


def start_mock_server(port, handler_class, name):
    """Start a mock server in a separate thread"""
    server = HTTPServer(('localhost', port), handler_class)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"✓ {name} started on port {port}")
    return server


def main():
    print("=" * 60)
    print("Health Monitor Test Environment")
    print("=" * 60)
    print()
    
    # Start mock services
    print("Starting mock services...")
    service1 = start_mock_server(8080, MockHealthHandler, "Service 1")
    service2 = start_mock_server(8081, MockHealthHandler, "Service 2")
    service3 = start_mock_server(8082, MockHealthHandler, "Service 3")
    incident_api = start_mock_server(9000, MockIncidentHandler, "Incident API")
    
    print()
    print("=" * 60)
    print("Mock services are running!")
    print("=" * 60)
    print()
    print("You can now test the health monitor:")
    print("  python3 scripts/monitor.py")
    print()
    print("Mock endpoints available:")
    print("  - http://localhost:8080/health (Service 1)")
    print("  - http://localhost:8081/health (Service 2)")
    print("  - http://localhost:8082/health (Service 3)")
    print("  - http://localhost:9000/api/incidents (Incident API)")
    print()
    print("Press Ctrl+C to stop the mock services...")
    print()
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nStopping mock services...")
        service1.shutdown()
        service2.shutdown()
        service3.shutdown()
        incident_api.shutdown()
        print("✓ All mock services stopped")
        print()


if __name__ == '__main__':
    main()

# Made with Bob
