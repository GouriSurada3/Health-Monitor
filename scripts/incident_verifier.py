import requests
import json
import time
from datetime import datetime
import uuid


class IncidentVerifier:
    """Verify incident creation API and ingestion"""
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.incident_config = config['incident_api']
    
    def verify_incident_api(self):
        """Verify incident creation and ingestion by checking response"""
        try:
            # Create a test incident and verify from response
            result = self._create_test_incident()
            
            if result and isinstance(result, dict) and result.get('success'):
                self.logger.log_incident_verification(
                    'SUCCESS',
                    {
                        'eventid': result.get('eventid'),
                        'deduplicationKey': result.get('deduplicationKey'),
                        'ingestion_verified': True,
                        'timestamp': datetime.now().isoformat()
                    }
                )
                return True
            else:
                error_msg = 'Failed to create test incident'
                if isinstance(result, dict):
                    error_msg = result.get('error', error_msg)
                    
                self.logger.log_incident_verification(
                    'FAILED',
                    {
                        'step': 'creation',
                        'error': error_msg
                    }
                )
                return False
                
        except Exception as e:
            self.logger.log_incident_verification(
                'FAILED',
                {'error': str(e), 'exception_type': type(e).__name__}
            )
            return False
    
    def _create_test_incident(self):
        """Create a test incident via API and verify from response"""
        try:
            test_incident_id = f"CSP004124567ocm-test-throughScript-{uuid.uuid4()}"
            
            incident_data = {
                "case": test_incident_id,
                "subject": "FW: EXTERNAL] Reported: Severity 3 Diagnostic file has been received - TS11111926 for ZZ",
                "reason": "changed",
                "country": "ID",
                "region": "AP",
                "missionTeam": "LA",
                "skill": "AC: MQ",
                "accountCMR": "0160103",
                "accountName": "PT BANK NEGARA INDONESIA (PERSERO), TBK",
                "entitlement": "Passport Advantage",
                "product": "Websphere Application Server - 1",
                "productVersion": "ACE 12.0.1",
                "serviceType": "Defect/BreakFix",
                "operatingSystem": "Linux",
                "linkToCase": "https://ibmsf.my.salesforce.com/lightning/r/case/5003p00002q8P98/view",
                "supportMission": "ZZ",
                "severity": "1",
                "receivedDatetimeUTC": "2024-06-20T02:41:59Z",
                "dayOfTheWeekUTC": "ABCD"
            }
            
            self.logger.log_info(f"Creating test incident: {test_incident_id}")
            
            response = requests.post(
                self.incident_config['url'],
                json=incident_data,
                timeout=self.incident_config['timeout'],
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                # Parse response to verify ingestion
                try:
                    response_data = response.json()
                    eventid = response_data.get('eventid')
                    deduplication_key = response_data.get('deduplicationKey')
                    
                    if eventid and deduplication_key:
                        self.logger.log_info(
                            f"Test incident created and ingested successfully. "
                            f"EventID: {eventid}, DeduplicationKey: {deduplication_key}"
                        )
                        return {
                            'success': True,
                            'eventid': eventid,
                            'deduplicationKey': deduplication_key,
                            'incident_id': test_incident_id
                        }
                    else:
                        self.logger.log_error(
                            f"Test incident created but response missing eventid or deduplicationKey. "
                            f"Response: {json.dumps(response_data)}"
                        )
                        return {
                            'success': False,
                            'error': 'Missing eventid or deduplicationKey in response'
                        }
                        
                except json.JSONDecodeError:
                    self.logger.log_error(
                        f"Test incident API returned invalid JSON. Response: {response.text}"
                    )
                    return {
                        'success': False,
                        'error': 'Invalid JSON response from incident API'
                    }
            else:
                self.logger.log_error(
                    f"Failed to create test incident. Status: {response.status_code}, "
                    f"Response: {response.text}"
                )
                return {
                    'success': False,
                    'error': f'HTTP {response.status_code}: {response.text}'
                }
                
        except requests.exceptions.Timeout:
            error_msg = f"Timeout while creating test incident (after {self.incident_config['timeout']}s)"
            self.logger.log_error(error_msg)
            return {'success': False, 'error': error_msg}
            
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error while creating test incident"
            self.logger.log_error(error_msg)
            return {'success': False, 'error': error_msg}
            
        except Exception as e:
            error_msg = f"Error creating test incident: {str(e)}"
            self.logger.log_error(error_msg)
            return {'success': False, 'error': error_msg}
    
    
    def create_real_incident(self, failed_services):
        """Create a real incident for failed services"""
        try:
            incident_id = f"incident-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            
            incident_data = {
                'incident_id': incident_id,
                'type': 'service_health_failure',
                'severity': 'high',
                'description': f"{len(failed_services)} service(s) are down or not responding",
                'timestamp': datetime.now().isoformat(),
                'source': 'health_monitor',
                'affected_services': [
                    {
                        'name': service['name'],
                        'status': service['status'],
                        'error': service.get('error', 'Unknown error')
                    }
                    for service in failed_services
                ],
                'metadata': {
                    'automated': True,
                    'alert_sent': True
                }
            }
            
            response = requests.post(
                self.incident_config['url'],
                json=incident_data,
                timeout=self.incident_config['timeout'],
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                try:
                    response_data = response.json()
                    eventid = response_data.get('eventid')
                    deduplication_key = response_data.get('deduplicationKey')
                    
                    if eventid and deduplication_key:
                        self.logger.log_info(
                            f"Real incident created and ingested successfully. "
                            f"IncidentID: {incident_id}, EventID: {eventid}, "
                            f"DeduplicationKey: {deduplication_key}"
                        )
                        return True
                    else:
                        self.logger.log_warning(
                            f"Incident created but response missing eventid or deduplicationKey. "
                            f"Response: {json.dumps(response_data)}"
                        )
                        return True  # Still consider it success if we got 200
                        
                except json.JSONDecodeError:
                    self.logger.log_warning(
                        f"Incident API returned non-JSON response: {response.text}"
                    )
                    return True  # Still consider it success if we got 200
            else:
                self.logger.log_error(
                    f"Failed to create real incident. Status: {response.status_code}, "
                    f"Response: {response.text}"
                )
                return False
                
        except requests.exceptions.Timeout:
            self.logger.log_error(
                f"Timeout while creating real incident (after {self.incident_config['timeout']}s)"
            )
            return False
            
        except requests.exceptions.ConnectionError:
            self.logger.log_error("Connection error while creating real incident")
            return False
            
        except Exception as e:
            self.logger.log_error(f"Error creating real incident: {str(e)}")
            return False

# Made with Bob
