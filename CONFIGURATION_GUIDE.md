# Health Monitor Configuration Guide

## Quick Setup for Your Environment

### 1. Update config/config.json

Replace the health endpoint URL with your actual server:

```json
{
  "health_endpoint": {
    "url": "http://your-actual-server:port/health",
    "timeout": 15
  }
}
```

### 2. Configure Incident API

Update with your incident creation endpoint:

```json
{
  "incident_api": {
    "url": "http://your-incident-server:port/api/incidents",
    "timeout": 15,
    "verify_ingestion_endpoint": "http://your-incident-server:port/api/incidents/verify"
  }
}
```

### 3. Set Up Email Alerts

Configure your email settings:

```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-monitoring-email@gmail.com",
    "sender_password": "your-app-password",
    "recipients": [
      "team-lead@company.com",
      "ops-team@company.com"
    ],
    "alert_subject": "🚨 OCM Health Monitor Alert - Services Down"
  }
}
```

## Understanding Your Health Endpoint Response

Your `/health` endpoint returns a comprehensive status of all microservices:

### Response Structure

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

## How the Monitor Works

### 1. Health Check Process

1. **Fetch Health Data**: Calls your `/health` endpoint
2. **Retry on Failure**: Retries 3 times with 5-second delays if:
   - HTTP status ≠ 200
   - Connection timeout
   - Network errors
3. **Parse Response**: Extracts all microservice statuses
4. **Identify Failures**: Collects all services in `failedServices` arrays
5. **Flag Critical**: Identifies critical services (`isCritical: true`)

### 2. What Gets Monitored

The monitor tracks:
- ✅ All microservices in `ocm_services`
- ✅ Ingestion functionality services
- ✅ UI functionality services  
- ✅ Notification functionality services
- ✅ Critical vs non-critical service status
- ✅ Response times for each service

### 3. When Alerts Are Sent

Email alerts are triggered when:
- ❌ Any service appears in `failedServices`
- ❌ Health endpoint is unreachable after 3 retries
- ❌ Incident API verification fails
- ⚠️ **Priority**: Critical services down get highlighted

### 4. Incident Creation

When services fail:
1. **Test Incident**: Creates a test incident to verify API works
2. **Real Incident**: If services are down, creates incident with:
   - List of failed services
   - Error details
   - Critical service flags
   - Timestamp

## Retry Logic Details

### Health Endpoint Retries

```
Attempt 1: Call /health
  ↓ (fails)
Wait 5 seconds
  ↓
Attempt 2: Call /health
  ↓ (fails)
Wait 5 seconds
  ↓
Attempt 3: Call /health
  ↓ (fails)
Mark as FAILED → Send Alert
```

### What Triggers Retry

- HTTP status code ≠ 200
- Connection timeout (after 15 seconds)
- Connection refused
- Network unreachable
- DNS resolution failure
- Any socket error

### What Doesn't Trigger Retry

- HTTP 200 with failed services in response (this is valid data)
- Successfully parsed JSON response

## Log File Structure

### Main Log: `logs/health_monitor.log`

```
2024-01-15 12:00:01 - INFO - ================================================================================
2024-01-15 12:00:01 - INFO - Health Monitor Started - 2024-01-15T12:00:01
2024-01-15 12:00:01 - INFO - ================================================================================
2024-01-15 12:00:01 - INFO - Step 1: Checking health endpoints...
2024-01-15 12:00:01 - INFO - Fetching health data (attempt 1/3)...
2024-01-15 12:00:02 - INFO - Health endpoint responded successfully (1234ms)
2024-01-15 12:00:02 - INFO - Overall health status: OK
2024-01-15 12:00:02 - INFO - INGESTION status: OK
2024-01-15 12:00:02 - INFO - UI status: OK
2024-01-15 12:00:02 - INFO - NOTIFICATION status: OK
2024-01-15 12:00:02 - INFO - Health check complete: 15 total services, 0 failed services
2024-01-15 12:00:02 - INFO - Step 2: Verifying incident API...
2024-01-15 12:00:03 - INFO - Test incident created successfully: test-abc-123
2024-01-15 12:00:05 - INFO - Incident test-abc-123 verified successfully. Ingestion confirmed.
2024-01-15 12:00:05 - INFO - Incident API verification: PASSED
2024-01-15 12:00:05 - INFO - All systems operational. No alerts needed.
```

### When Failures Occur

```
2024-01-15 12:00:01 - ERROR - CRITICAL: 2 critical service(s) are down: normalizer, datalayer
2024-01-15 12:00:01 - INFO - Step 3: Processing alerts...
2024-01-15 12:00:01 - INFO - Creating incident for failed services...
2024-01-15 12:00:02 - INFO - Real incident created successfully: incident-20240115-120001
2024-01-15 12:00:02 - INFO - Sending email alerts...
2024-01-15 12:00:03 - INFO - Email alerts sent successfully
```

## Testing Your Setup

### 1. Test Health Endpoint Manually

```bash
curl -X GET http://your-server:port/health | jq
```

Expected: JSON response with all microservices

### 2. Test Monitor Manually

```bash
cd /path/to/health-monitor
source venv/bin/activate
python3 scripts/monitor.py
```

Check `logs/health_monitor.log` for results

### 3. Test Email Configuration

The monitor will send a test email on first failure. Verify:
- Email arrives at recipient addresses
- HTML formatting displays correctly
- All failed services are listed

### 4. Simulate Failure

Temporarily modify config to point to wrong URL:
```json
"health_endpoint": {
  "url": "http://localhost:9999/health",
  "timeout": 5
}
```

Run monitor - should retry 3 times and send alert.

## Monitoring Best Practices

### 1. Critical Services

Ensure critical services are properly flagged in your health endpoint:
```json
{
  "microservice": "normalizer",
  "isCritical": true  // ← Important!
}
```

Critical services get priority in alerts and logs.

### 2. Response Times

Monitor response times in logs:
- Normal: < 100ms
- Warning: 100-500ms
- Slow: > 500ms

### 3. Log Rotation

Logs auto-rotate at 10MB. Keep last 5 files:
```
health_monitor.log
health_monitor.log.1
health_monitor.log.2
health_monitor.log.3
health_monitor.log.4
```

### 4. Cron Schedule

Default: Every hour at minute 0
```
0 * * * * /path/to/health-monitor/venv/bin/python3 /path/to/health-monitor/scripts/monitor.py
```

Adjust as needed:
- Every 30 min: `*/30 * * * *`
- Every 15 min: `*/15 * * * *`
- Every 5 min: `*/5 * * * *`

## Troubleshooting

### Issue: "Failed to fetch health data after all retry attempts"

**Causes:**
- Health endpoint URL is incorrect
- Server is down
- Network connectivity issues
- Firewall blocking requests

**Solutions:**
1. Verify URL: `curl http://your-server:port/health`
2. Check server status
3. Test network: `ping your-server`
4. Check firewall rules

### Issue: "No email alerts received"

**Causes:**
- SMTP credentials incorrect
- Gmail App Password not used
- Recipients list empty
- SMTP port blocked

**Solutions:**
1. Verify SMTP settings in config
2. Use Gmail App Password (not regular password)
3. Test SMTP: `telnet smtp.gmail.com 587`
4. Check logs for email errors

### Issue: "All services showing as DOWN"

**Causes:**
- Health endpoint returning wrong format
- JSON parsing error
- Missing required fields

**Solutions:**
1. Check health endpoint response format
2. Verify JSON structure matches expected format
3. Look for parsing errors in logs

## Advanced Configuration

### Custom Retry Settings

```json
"monitoring": {
  "retry_attempts": 5,        // Increase retries
  "retry_delay_seconds": 10   // Longer delay between retries
}
```

### Longer Timeout

```json
"health_endpoint": {
  "timeout": 30  // 30 seconds for slow networks
}
```

### More Log History

```json
"logging": {
  "max_log_size_mb": 50,  // Larger log files
  "backup_count": 10      // Keep more backups
}
```

## Support Checklist

Before reporting issues:

- [ ] Verified health endpoint URL is correct
- [ ] Tested health endpoint manually with curl
- [ ] Checked logs/health_monitor.log for errors
- [ ] Confirmed SMTP credentials are correct
- [ ] Tested email sending manually
- [ ] Verified Python dependencies installed
- [ ] Checked cron job is running (if scheduled)
- [ ] Reviewed this configuration guide

## Quick Reference

| Component | Location | Purpose |
|-----------|----------|---------|
| Main Script | `scripts/monitor.py` | Orchestrates monitoring |
| Health Checker | `scripts/health_checker.py` | Fetches and parses health data |
| Config File | `config/config.json` | All settings |
| Main Log | `logs/health_monitor.log` | Detailed execution logs |
| Cron Log | `logs/cron.log` | Scheduled execution output |

---

**Last Updated**: 2024-01-15
**Monitor Version**: 2.0 (Unified Health Endpoint)