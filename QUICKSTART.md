# Quick Start Guide - Health Monitor

Get your health monitoring system up and running in 5 minutes!

## Prerequisites

- Python 3.7+
- Access to your health endpoint
- Email account for alerts (Gmail recommended)

## Step 1: Initial Setup (2 minutes)

```bash
cd health-monitor

# Run setup script
bash setup.sh
```

This creates a virtual environment and installs dependencies.

## Step 2: Configure Your Health Endpoint (1 minute)

Edit `config/config.json`:

```json
{
  "health_endpoint": {
    "url": "http://YOUR-SERVER:PORT/health",
    "timeout": 15
  }
}
```

**Replace `YOUR-SERVER:PORT` with your actual server address.**

## Step 3: Test Your Configuration (1 minute)

```bash
# Activate virtual environment
source venv/bin/activate

# Test the health endpoint
python3 test_health_endpoint.py
```

You should see:
- ✅ Connection successful
- ✅ JSON response parsed
- 📊 List of all microservices
- ✅ Status of each functionality

If you see errors, check:
- Is the URL correct?
- Is the server running?
- Can you access it: `curl http://YOUR-SERVER:PORT/health`

## Step 4: Configure Email Alerts (1 minute)

Edit `config/config.json`:

```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipients": [
      "team@company.com"
    ]
  }
}
```

### For Gmail:
1. Enable 2-Factor Authentication
2. Go to: https://myaccount.google.com/apppasswords
3. Generate an "App Password" for Mail
4. Use that password (not your regular password)

## Step 5: Run Your First Check (30 seconds)

```bash
# Still in virtual environment
python3 scripts/monitor.py
```

Check the output:
- ✅ Health check results
- ✅ Incident API test
- ✅ Email sent (if failures detected)

View the log:
```bash
cat logs/health_monitor.log
```

## Step 6: Set Up Hourly Monitoring (30 seconds)

```bash
bash setup_cron.sh
```

This creates a cron job that runs every hour.

Verify it's set up:
```bash
crontab -l
```

You should see:
```
0 * * * * /path/to/health-monitor/venv/bin/python3 /path/to/health-monitor/scripts/monitor.py >> /path/to/health-monitor/logs/cron.log 2>&1
```

## Done! 🎉

Your health monitor is now:
- ✅ Checking your health endpoint every hour
- ✅ Retrying 3 times on failures
- ✅ Logging all results
- ✅ Sending email alerts on issues
- ✅ Creating incidents for failures

## What Happens Now?

### Every Hour:
1. Monitor fetches `/health` endpoint
2. Parses all microservice statuses
3. Identifies any failures
4. Retries 3 times if endpoint is unreachable
5. Logs everything to `logs/health_monitor.log`
6. If failures detected:
   - Creates an incident via API
   - Sends email alert to recipients
   - Highlights critical services

### When Services Fail:
You'll receive an email with:
- List of failed services
- Error details
- Critical service indicators
- Response times
- Timestamp

### Monitoring the Monitor:
```bash
# View latest logs
tail -f logs/health_monitor.log

# View cron execution
tail -f logs/cron.log

# Check for errors
grep ERROR logs/health_monitor.log

# Check for critical failures
grep CRITICAL logs/health_monitor.log
```

## Common Issues

### "Connection refused"
- Check if server is running
- Verify URL is correct
- Test: `curl http://YOUR-SERVER:PORT/health`

### "No email received"
- Check spam folder
- Verify SMTP credentials
- For Gmail, use App Password
- Check logs: `grep email logs/health_monitor.log`

### "Cron not running"
- Verify cron job: `crontab -l`
- Check cron log: `cat logs/cron.log`
- Ensure scripts are executable: `ls -la scripts/`

## Customization

### Change Check Frequency

Edit crontab:
```bash
crontab -e
```

Common schedules:
- Every 30 minutes: `*/30 * * * *`
- Every 15 minutes: `*/15 * * * *`
- Every 5 minutes: `*/5 * * * *`
- Daily at 9 AM: `0 9 * * *`

### Adjust Retry Settings

Edit `config/config.json`:
```json
{
  "monitoring": {
    "retry_attempts": 5,
    "retry_delay_seconds": 10
  }
}
```

### Add More Recipients

Edit `config/config.json`:
```json
{
  "email": {
    "recipients": [
      "team-lead@company.com",
      "ops-team@company.com",
      "on-call@company.com"
    ]
  }
}
```

## Understanding Your Health Response

Your `/health` endpoint returns:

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
  "ingestion": { "status": "OK", ... },
  "ui": { "status": "OK", ... },
  "notification": { "status": "OK", ... }
}
```

The monitor:
- ✅ Tracks each microservice individually
- ✅ Identifies critical services (`isCritical: true`)
- ✅ Monitors response times
- ✅ Checks all functionalities (ingestion, ui, notification)
- ✅ Retries on network failures

## Next Steps

1. **Review Configuration Guide**: See `CONFIGURATION_GUIDE.md` for detailed setup
2. **Check Logs Regularly**: Monitor `logs/health_monitor.log`
3. **Test Failure Scenarios**: Temporarily break a service to test alerts
4. **Customize Alerts**: Adjust email templates in `scripts/email_alerter.py`
5. **Monitor Critical Services**: Ensure critical services are flagged in health endpoint

## Support

For detailed information:
- **Configuration**: See `CONFIGURATION_GUIDE.md`
- **Full Documentation**: See `README.md`
- **Logs**: Check `logs/health_monitor.log`

## Quick Reference Commands

```bash
# Test configuration
python3 test_health_endpoint.py

# Run monitor manually
source venv/bin/activate
python3 scripts/monitor.py

# View logs
tail -f logs/health_monitor.log

# Check cron job
crontab -l

# Edit cron schedule
crontab -e

# View cron output
cat logs/cron.log
```

---

**Setup Time**: ~5 minutes  
**Monitoring Frequency**: Every hour (customizable)  
**Retry Attempts**: 3 times with 5-second delays  
**Log Retention**: 5 backup files, 10MB each  

🎯 **Your system is now being monitored 24/7!**