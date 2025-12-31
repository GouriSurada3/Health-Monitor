import requests
import time
from datetime import datetime


class HealthChecker:
    """Check health endpoints of services"""
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.retry_attempts = config['monitoring']['retry_attempts']
        self.retry_delay = config['monitoring']['retry_delay_seconds']
    
    def check_all_services(self):
        """Check health of the unified health endpoint and parse all microservices"""
        health_endpoint = self.config['health_endpoint']
        
        # Try to fetch health data with retry logic
        health_data = self._fetch_health_data_with_retry(health_endpoint)
        
        if not health_data:
            # If we couldn't fetch health data after retries, return failure
            return [], [{
                'name': 'Health Endpoint',
                'url': health_endpoint['url'],
                'status': 'DOWN',
                'error': 'Failed to fetch health data after all retry attempts',
                'timestamp': datetime.now().isoformat()
            }]
        
        # Parse the health response and extract service statuses
        all_services, failed_services = self._parse_health_response(health_data, health_endpoint['url'])
        
        return all_services, failed_services
    
    def _fetch_health_data_with_retry(self, endpoint):
        """Fetch health data with retry logic"""
        url = endpoint['url']
        timeout = endpoint['timeout']
        
        for attempt in range(1, self.retry_attempts + 1):
            try:
                self.logger.log_info(f"Fetching health data (attempt {attempt}/{self.retry_attempts})...")
                start_time = time.time()
                response = requests.get(url, timeout=timeout)
                response_time = round((time.time() - start_time) * 1000, 2)

                # response.status_code = 500  # For testing purposes, simulate a server error

                if response.status_code == 200:
                    self.logger.log_info(f"Health endpoint responded successfully ({response_time}ms)")
                    return response.json()
                else:
                    self.logger.log_warning(
                        f"Health endpoint returned HTTP {response.status_code}, "
                        f"retrying ({attempt}/{self.retry_attempts})..."
                    )
                    if attempt < self.retry_attempts:
                        time.sleep(self.retry_delay)
                        continue
                    else:
                        self.logger.log_error(f"Health endpoint failed after {self.retry_attempts} attempts")
                        return None
                        
            except requests.exceptions.Timeout:
                self.logger.log_warning(
                    f"Health endpoint timed out after {timeout}s, "
                    f"retrying ({attempt}/{self.retry_attempts})..."
                )
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    self.logger.log_error(f"Health endpoint timed out after {self.retry_attempts} attempts")
                    return None
                    
            except requests.exceptions.ConnectionError:
                self.logger.log_warning(
                    f"Connection to health endpoint failed, "
                    f"retrying ({attempt}/{self.retry_attempts})..."
                )
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    self.logger.log_error(f"Connection failed after {self.retry_attempts} attempts")
                    return None
                    
            except Exception as e:
                self.logger.log_warning(
                    f"Error fetching health data: {str(e)}, "
                    f"retrying ({attempt}/{self.retry_attempts})..."
                )
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    self.logger.log_error(f"Failed to fetch health data after {self.retry_attempts} attempts: {str(e)}")
                    return None
        
        return None
    
    def _parse_health_response(self, health_data, url):
        """Parse the unified health response and extract service statuses"""
        all_services = []
        failed_services = []
        
        try:
            overall_status = health_data.get('status', 'UNKNOWN')
            
            # Log overall status
            self.logger.log_info(f"Overall health status: {overall_status}")
            
            # Process OCM services
            if 'ocm_services' in health_data:
                ocm_services = health_data['ocm_services']
                
                # Process successful services
                for service in ocm_services.get('successfullServices', []):
                    service_info = {
                        'name': service['microservice'],
                        'category': 'ocm_services',
                        'url': url,
                        'status': 'UP',
                        'http_status': service['status'],
                        'response_time': f"{service['responseTime_ms']}ms",
                        'is_critical': service.get('isCritical', False),
                        'timestamp': datetime.now().isoformat()
                    }
                    all_services.append(service_info)
                    self.logger.log_health_check(
                        service['microservice'],
                        'UP',
                        response_time=service['responseTime_ms']
                    )
                
                # Process failed services
                for service in ocm_services.get('failedServices', []):
                    service_info = {
                        'name': service.get('microservice', 'Unknown'),
                        'category': 'ocm_services',
                        'url': url,
                        'status': 'DOWN',
                        'http_status': service.get('status', 'N/A'),
                        'error': service.get('error', 'Service failed'),
                        'is_critical': service.get('isCritical', False),
                        'timestamp': datetime.now().isoformat()
                    }
                    all_services.append(service_info)
                    failed_services.append(service_info)
                    self.logger.log_health_check(
                        service.get('microservice', 'Unknown'),
                        'DOWN',
                        error=service.get('error', 'Service failed')
                    )
            
            # Process functionality-specific services (ingestion, ui, notification)
            for functionality in ['ingestion', 'ui', 'notification']:
                if functionality in health_data:
                    func_data = health_data[functionality]
                    func_status = func_data.get('status', 'UNKNOWN')
                    
                    # Log functionality status
                    self.logger.log_info(f"{functionality.upper()} status: {func_status}")
                    
                    # Process failed services in this functionality
                    for service in func_data.get('failedServices', []):
                        # Check if we already recorded this service
                        service_name = service.get('microservice', 'Unknown')
                        if not any(s['name'] == service_name and s['category'] == functionality for s in all_services):
                            service_info = {
                                'name': service_name,
                                'category': functionality,
                                'url': url,
                                'status': 'DOWN',
                                'http_status': service.get('status', 'N/A'),
                                'error': service.get('error', f'{functionality} service failed'),
                                'is_critical': service.get('isCritical', False),
                                'timestamp': datetime.now().isoformat()
                            }
                            all_services.append(service_info)
                            failed_services.append(service_info)
                            self.logger.log_health_check(
                                service_name,
                                'DOWN',
                                error=service.get('error', f'{functionality} service failed')
                            )
            
            # Summary logging
            self.logger.log_info(
                f"Health check complete: {len(all_services)} total services, "
                f"{len(failed_services)} failed services"
            )
            
            # Log critical failures
            critical_failures = [s for s in failed_services if s.get('is_critical', False)]
            if critical_failures:
                self.logger.log_error(
                    f"CRITICAL: {len(critical_failures)} critical service(s) are down: "
                    f"{', '.join([s['name'] for s in critical_failures])}"
                )
            
            return all_services, failed_services
            
        except Exception as e:
            self.logger.log_error(f"Error parsing health response: {str(e)}")
            return [], [{
                'name': 'Health Parser',
                'url': url,
                'status': 'DOWN',
                'error': f'Failed to parse health response: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }]

# Made with Bob
