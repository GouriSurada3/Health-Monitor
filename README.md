# Health Monitor System

A comprehensive health monitoring system that checks service endpoints, verifies incident API functionality, logs all activities, and sends email alerts when issues are detected.

## Features

- ✅ **Unified Health Endpoint Monitoring**: Monitors a single health endpoint that reports status of all microservices
- ✅ **Microservice Status Parsing**: Parses and tracks individual microservice health from unified response
- ✅ **Critical Service Detection**: Identifies and prioritizes critical service failures
- ✅ **Retry Logic**: 3 configurable retry attempts with delays for transient failures
- ✅ **Incident API Verification**: Tests incident creation and ingestion
- ✅ **Comprehensive Logging**: Rotating log files with detailed information
- ✅ **Email Alerts**: HTML and plain text email notifications on failures
- ✅ **Automated Scheduling**: Cron job setup for hourly monitoring
- ✅ **Configurable**: JSON-based configuration for easy customization

## Project Structure

```
health-monitor/
├── config/
│   └── config.json          # Configuration file
├── logs/
│   ├── health_monitor.log   # Main log file (auto-created)
│   └── cron.log            # Cron execution log (auto-created)
├── scripts/
│   ├── monitor.py          # Main orchestration script
│   ├── logger.py           # Logging utility
│   ├── health_checker.py   # Health endpoint checker
│   ├── incident_verifier.py # Incident API verifier
│   └── email_alerter.py    # Email alert sender
├── requirements.txt         # Python dependencies
├── setup.sh                # Setup script
├── setup_cron.sh           # Cron job setup script
└── README.md               # This file
```

## Prerequisites

- Python 3.7 or higher
- pip (Python package manager)
- Access to SMTP server for email alerts (e.g., Gmail)
- Linux/Unix system with cron (for scheduled execution)

## Installation

### 1. Clone or Download the Project

```bash
cd /path/to/health-monitor
```

### 2. Run Setup Script

```bash
chmod +x setup.sh
bash setup.sh
```

This will:
- Create a virtual environment
- Install required dependencies
- Make scripts executable
- Create necessary directories

### 3. Configure the System

Edit `config/config.json` with your settings:

```json
{
  "health_endpoint": {
    "url": "http://your-server:port/health",
    "timeout": 15
  },
  "incident_api": {
    "url": "http://your-incident-api:port/api/incidents",
    "timeout": 15,
    "verify_ingestion_endpoint": "http://your-incident-api:port/api/incidents/verify"
  },
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipients": [
      "admin@example.com"
    ]
  }
}
```

#### Gmail Setup (if using Gmail):

1. Enable 2-Factor Authentication on your Google account
2. Generate an App Password:
   - Go to Google Account → Security → 2-Step Verification → App passwords
   - Generate a new app password for "Mail"
   - Use this password in the config file

### 4. Test the Monitor

```bash
# Activate virtual environment
source venv/bin/activate

# Run the monitor manually
python3 scripts/monitor.py
```

### 5. Set Up Cron Job (for hourly execution)

```bash
chmod +x setup_cron.sh
bash setup_cron.sh
```

This will create a cron job that runs the monitor every hour.

## Configuration Options

### Health Endpoint

```json
"health_endpoint": {
  "url": "http://your-server:port/health",
  "timeout": 15
}
```

- `url`: Unified health check endpoint URL that returns status of all microservices
- `timeout`: Request timeout in seconds

**Note**: The health endpoint should return a JSON response containing:
- Overall status
- OCM services status (with `successfullServices` and `failedServices` arrays)
- Functionality-specific statuses (ingestion, ui, notification)
- Each service should include: `microservice`, `status`, `responseTime_ms`, `isCritical`

### Incident API

```json
"incident_api": {
  "url": "http://localhost:9000/api/incidents",
  "timeout": 15,
  "verify_ingestion_endpoint": "http://localhost:9000/api/incidents/verify"
}
```

- `url`: Endpoint for creating incidents
- `timeout`: Request timeout in seconds
- `verify_ingestion_endpoint`: Endpoint to verify incident ingestion

### Email Configuration

```json
"email": {
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "sender_email": "your-email@gmail.com",
  "sender_password": "your-app-password",
  "recipients": ["admin1@example.com", "admin2@example.com"],
  "alert_subject": "Health Monitor Alert - Services Down"
}
```

### Logging Configuration

```json
"logging": {
  "log_file": "logs/health_monitor.log",
  "max_log_size_mb": 10,
  "backup_count": 5,
  "log_level": "INFO"
}
```

- `log_file`: Path to log file
- `max_log_size_mb`: Maximum log file size before rotation
- `backup_count`: Number of backup log files to keep
- `log_level`: Logging level (DEBUG, INFO, WARNING, ERROR)

### Monitoring Configuration

```json
"monitoring": {
  "check_interval_seconds": 3600,
  "retry_attempts": 3,
  "retry_delay_seconds": 5
}
```

- `check_interval_seconds`: How often to run (used for documentation)
- `retry_attempts`: Number of retry attempts for failed checks
- `retry_delay_seconds`: Delay between retry attempts

## Usage

### Manual Execution

```bash
# Activate virtual environment
source venv/bin/activate

# Run with default config
python3 scripts/monitor.py

# Run with custom config
python3 scripts/monitor.py /path/to/custom/config.json
```

### Scheduled Execution (Cron)

After running `setup_cron.sh`, the monitor will run automatically every hour.

View cron jobs:
```bash
crontab -l
```

Edit cron schedule:
```bash
crontab -e
```

Common cron schedules:
- Every hour: `0 * * * *`
- Every 30 minutes: `*/30 * * * *`
- Every 15 minutes: `*/15 * * * *`
- Every day at 9 AM: `0 9 * * *`

## Logs

### Main Log File
Location: `logs/health_monitor.log`

Contains:
- Health check results
- Incident API verification results
- Email alert status
- Errors and warnings

### Cron Log File
Location: `logs/cron.log`

Contains:
- Cron execution output
- Any errors during scheduled runs

## Email Alerts

When services fail or incident API verification fails, an email alert is sent with:

- List of failed services with details
- Error messages
- Response times
- Timestamp
- Incident API status

The email includes both HTML (formatted) and plain text versions.

## Troubleshooting

### Monitor Not Running

1. Check if virtual environment is activated
2. Verify Python dependencies are installed: `pip list`
3. Check log files for errors

### Email Alerts Not Sending

1. Verify SMTP credentials in config.json
2. For Gmail, ensure App Password is used (not regular password)
3. Check firewall/network settings for SMTP port (587)
4. Review logs for email-related errors

### Cron Job Not Executing

1. Verify cron job exists: `crontab -l`
2. Check cron log: `cat logs/cron.log`
3. Ensure scripts have execute permissions
4. Verify paths in cron job are absolute

### Services Always Showing as Down

1. Verify service URLs in config.json
2. Check if services are actually running
3. Test URLs manually: `curl http://service-url/health`
4. Check network connectivity from the VM

## API Requirements

### Health Endpoint Expected Response

Your unified health endpoint should return HTTP 200 with a comprehensive status of all microservices:

```json
{
  "status": "OK",
  "ocm_services": {
    "failedServices": [],
    "successfullServices": [
      {
        "status": 200,
        "microservice": "normalizer",
        "isCritical": true,
        "responseTime_ms": 46
      },
      {
        "status": 200,
        "microservice": "datalayer",
        "isCritical": true,
        "responseTime_ms": 58
      }
    ]
  },
  "ingestion": {
    "status": "OK",
    "failedServices": [],
    "successfullServices": [...]
  },
  "ui": {
    "status": "OK",
    "failedServices": [],
    "successfullServices": [...]
  },
  "notification": {
    "status": "OK",
    "failedServices": [],
    "successfullServices": [...]
  }
}
```

**Key Fields:**
- `status`: Overall health status ("OK" or "FAILED")
- `ocm_services`: All OCM microservices status
- `ingestion`, `ui`, `notification`: Functionality-specific service statuses
- `failedServices`: Array of services that are down
- `successfullServices`: Array of operational services
- `isCritical`: Boolean flag indicating if service is critical
- `responseTime_ms`: Service response time in milliseconds

**Retry Logic:**
The monitor will retry the health endpoint 3 times (configurable) with a 5-second delay between attempts if:
- HTTP status is not 200
- Connection timeout occurs
- Connection is refused
- Any network error occurs

### Incident API Expected Endpoints

**Create Incident (POST):**
```
POST /api/incidents
Content-Type: application/json

{
  "incident_id": "incident-123",
  "type": "service_health_failure",
  "severity": "high",
  "description": "Service down",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

**Verify Ingestion (GET):**
```
GET /api/incidents/verify/{incident_id}

Response:
{
  "exists": true,
  "ingested": true
}
```

## Exit Codes

- `0`: All systems operational
- `1`: One or more services failed or incident API verification failed
- `2`: Critical error in monitor execution

## Maintenance

### Updating Configuration

1. Edit `config/config.json`
2. No need to restart cron job
3. Changes take effect on next execution

### Viewing Logs

```bash
# View latest logs
tail -f logs/health_monitor.log

# View cron logs
tail -f logs/cron.log

# Search for errors
grep ERROR logs/health_monitor.log
```

### Cleaning Old Logs

Log rotation is automatic, but you can manually clean:

```bash
# Remove old backup logs
rm logs/health_monitor.log.*

# Clear cron log
> logs/cron.log
```

## Support

For issues or questions:
1. Check the logs for detailed error messages
2. Verify configuration settings
3. Test components individually
4. Review this README for troubleshooting steps

## License

This project is provided as-is for monitoring purposes.