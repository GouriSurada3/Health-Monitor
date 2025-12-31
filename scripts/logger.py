import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime
import json
import pytz


class HealthMonitorLogger:
    """Custom logger for health monitoring with rotation and formatting"""
    
    def __init__(self, config):
        self.config = config
        self.logger = self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger with rotating file handler"""
        logger = logging.getLogger('HealthMonitor')
        logger.setLevel(getattr(logging, self.config['logging']['log_level']))
        
        # Clear any existing handlers to prevent duplicates
        if logger.handlers:
            logger.handlers.clear()
        
        # Prevent propagation to root logger
        logger.propagate = False
        
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(self.config['logging']['log_file'])
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Rotating file handler (appends to file, doesn't overwrite)
        max_bytes = self.config['logging']['max_log_size_mb'] * 1024 * 1024
        handler = RotatingFileHandler(
            self.config['logging']['log_file'],
            maxBytes=max_bytes,
            backupCount=self.config['logging']['backup_count'],
            mode='a'  # Explicitly set append mode
        )
        
        # Formatter with IST timezone
        formatter = ISTFormatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S IST'
        )
        handler.setFormatter(formatter)
        
        # Console handler for debugging
        console_handler = logging.StreamHandler()
        console_formatter = ISTFormatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S IST'
        )
        console_handler.setFormatter(console_formatter)
        
        logger.addHandler(handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def log_health_check(self, service_name, status, response_time=None, error=None):
        """Log health check results"""
        log_data = {
            'timestamp': datetime.now().isoformat(),
            'service': service_name,
            'status': status,
            'response_time_ms': response_time,
            'error': error
        }
        
        if status == 'UP':
            self.logger.info(f"Health Check - {json.dumps(log_data)}")
        else:
            self.logger.error(f"Health Check Failed - {json.dumps(log_data)}")
    
    def log_incident_verification(self, status, details):
        """Log incident API verification results"""
        log_data = {
            'timestamp': datetime.now().isoformat(),
            'type': 'incident_verification',
            'status': status,
            'details': details
        }
        
        if status == 'SUCCESS':
            self.logger.info(f"Incident Verification - {json.dumps(log_data)}")
        else:
            self.logger.error(f"Incident Verification Failed - {json.dumps(log_data)}")
    
    def log_email_alert(self, recipients, status, error=None):
        """Log email alert sending"""
        log_data = {
            'timestamp': datetime.now().isoformat(),
            'type': 'email_alert',
            'recipients': recipients,
            'status': status,
            'error': error
        }
        
        if status == 'SENT':
            self.logger.info(f"Email Alert - {json.dumps(log_data)}")
        else:
            self.logger.error(f"Email Alert Failed - {json.dumps(log_data)}")
    
    def log_error(self, message, exception=None):
        """Log general errors"""
        if exception:
            self.logger.error(f"{message}: {str(exception)}", exc_info=True)
        else:
            self.logger.error(message)
    
    def log_info(self, message):
        """Log general information"""
        self.logger.info(message)
    
    def log_warning(self, message):
        """Log warnings"""
        self.logger.warning(message)

class ISTFormatter(logging.Formatter):
    """Custom formatter to show timestamps in IST"""
    
    def formatTime(self, record, datefmt=None):
        """Override formatTime to use IST timezone"""
        ist = pytz.timezone('Asia/Kolkata')
        dt = datetime.fromtimestamp(record.created, ist)
        if datefmt:
            return dt.strftime(datefmt)
        else:
            return dt.strftime('%Y-%m-%d %H:%M:%S IST')


# Made with Bob
