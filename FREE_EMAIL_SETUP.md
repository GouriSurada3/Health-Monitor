# Free Email Setup - Step by Step Guide

## ✅ Yes, You Can Send Emails Completely FREE!

You have several free options. Gmail is the easiest and most reliable.

---

## Option 1: Gmail (Recommended - 100% Free)

### Why Gmail?
- ✅ Completely FREE forever
- ✅ 500 emails per day (way more than you need)
- ✅ Most reliable delivery
- ✅ Takes only 5 minutes to set up
- ✅ No credit card required

### Step-by-Step Setup (5 Minutes)

#### Step 1: Create Free Gmail Account (2 minutes)

1. **Go to**: https://accounts.google.com/signup
2. **Fill in**:
   - First name: Your name (or "Health Monitor")
   - Last name: Your last name (or "System")
   - Username: Choose any available name
     - Example: `yourcompany-health-monitor@gmail.com`

       ******* Used - `systemhealthmonitor12@gmail.com` ********
       ******* Password - `Health.Monitor.System@546` ********

     - Example: `myproject-alerts@gmail.com`
   - Password: Create a strong password
3. **Click**: Next
4. **Phone verification**: Enter your phone number (required by Google)
5. **Verify**: Enter the code sent to your phone
6. **Complete**: Skip optional steps, click "Next" until done

**✅ You now have a free Gmail account!**

#### Step 2: Enable 2-Factor Authentication (2 minutes)

1. **Go to**: https://myaccount.google.com/security
2. **Find**: "2-Step Verification" section
3. **Click**: "Get started"
4. **Follow wizard**:
   - Enter your password
   - Choose phone verification method (SMS or call)
   - Enter verification code
   - Click "Turn on"

**✅ 2FA is now enabled!**

#### Step 3: Generate App Password (1 minute)

1. **Go to**: https://myaccount.google.com/apppasswords
   - Or: Google Account → Security → 2-Step Verification → App passwords
2. **Sign in again** if prompted
3. **Select**:
   - App: "Mail"
   - Device: "Other (Custom name)"
   - Type: "Health Monitor"
4. **Click**: "Generate"
5. **Copy the 16-character password**
   - Example: `abcd efgh ijkl mnop`

   ********* My App Password: `zmwz jbmq bqhh osid` ************
   
   - ⚠️ **IMPORTANT**: Save this immediately! You won't see it again

**✅ You now have your SMTP credentials!**

#### Step 4: Update Configuration

Edit `config/config.json`:

```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "yourcompany-health-monitor@gmail.com",
    "sender_password": "abcdefghijklmnop",
    "recipients": [
      "your-work-email@company.com"
    ],
    "alert_subject": "🚨 Health Monitor Alert"
  }
}
```

**Replace**:
- `yourcompany-health-monitor@gmail.com` → Your new Gmail address
- `abcdefghijklmnop` → Your 16-character App Password (remove spaces)
- `your-work-email@company.com` → Where you want to receive alerts

#### Step 5: Test It!

```bash
cd health-monitor
source venv/bin/activate
python3 scripts/monitor.py
```

If services are healthy, temporarily break the config to test email:
```json
"health_endpoint": {
  "url": "http://localhost:9999/health",  // Wrong URL
  "timeout": 5
}
```

Run again - you should receive an email! Then restore correct URL.

---

## Option 2: Outlook/Hotmail (Also Free)

### Why Outlook?
- ✅ Completely FREE
- ✅ 300 emails per day
- ✅ No App Password needed
- ✅ Simpler setup (no 2FA required)

### Setup Steps:

#### Step 1: Create Account (2 minutes)
1. **Go to**: https://outlook.live.com/
2. **Click**: "Create free account"
3. **Choose**: Email address (e.g., `yourname@outlook.com`)
4. **Create**: Password
5. **Complete**: Basic info
6. **Verify**: Phone or email

#### Step 2: Configure (1 minute)

Edit `config/config.json`:

```json
{
  "email": {
    "smtp_server": "smtp-mail.outlook.com",
    "smtp_port": 587,
    "sender_email": "yourname@outlook.com",
    "sender_password": "your-outlook-password",
    "recipients": [
      "your-work-email@company.com"
    ]
  }
}
```

**That's it!** No App Password needed for Outlook.

---

## Option 3: SendGrid (Free Tier - Best for Production)

### Why SendGrid?
- ✅ 100 emails per day FREE
- ✅ Better for production
- ✅ Email analytics
- ✅ Better deliverability

### Setup Steps:

#### Step 1: Sign Up (2 minutes)
1. **Go to**: https://signup.sendgrid.com/
2. **Fill in**: Email, password, company info
3. **Verify**: Email address
4. **Complete**: Account setup

#### Step 2: Create API Key (1 minute)
1. **Go to**: Settings → API Keys
2. **Click**: "Create API Key"
3. **Name**: "Health Monitor"
4. **Permissions**: "Full Access" or "Mail Send"
5. **Create & Copy**: The API key

#### Step 3: Verify Sender (2 minutes)
1. **Go to**: Settings → Sender Authentication
2. **Click**: "Verify a Single Sender"
3. **Fill in**: Your email details
4. **Verify**: Check your email and click verification link

#### Step 4: Configure

```json
{
  "email": {
    "smtp_server": "smtp.sendgrid.net",
    "smtp_port": 587,
    "sender_email": "your-verified-email@company.com",
    "sender_password": "YOUR_SENDGRID_API_KEY",
    "recipients": [
      "alerts@company.com"
    ]
  }
}
```

---

## Quick Comparison

| Service | Free Limit | Setup Time | Best For |
|---------|-----------|------------|----------|
| **Gmail** | 500/day | 5 min | Most users (Recommended) |
| **Outlook** | 300/day | 3 min | Simplest setup |
| **SendGrid** | 100/day | 5 min | Production use |

---

## Recommended: Gmail Setup

**For your health monitor, I recommend Gmail because:**

1. ✅ **Completely free** - No credit card, no trial period
2. ✅ **500 emails/day** - Your monitor sends ~24/day (hourly checks)
3. ✅ **Most reliable** - Best email delivery rates
4. ✅ **Easy setup** - Just 5 minutes
5. ✅ **Familiar** - Everyone knows Gmail

---

## Complete Gmail Setup Example

Let's say you want to create: `mycompany-monitor@gmail.com`

### 1. Create Account
```
Go to: https://accounts.google.com/signup
Username: mycompany-monitor
Password: YourStrongPassword123!
Phone: Your phone number
```

### 2. Enable 2FA
```
Go to: https://myaccount.google.com/security
Click: 2-Step Verification → Get started
Verify: Your phone
```

### 3. Get App Password
```
Go to: https://myaccount.google.com/apppasswords
Select: Mail → Other (Health Monitor)
Copy: abcd efgh ijkl mnop
```

### 4. Update Config
```json
{
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "mycompany-monitor@gmail.com",
    "sender_password": "abcdefghijklmnop",
    "recipients": [
      "your-email@company.com"
    ]
  }
}
```

### 5. Test
```bash
python3 scripts/monitor.py
```

**Done!** You're now sending free email alerts! 🎉

---

## Troubleshooting

### "Authentication failed"
- ✅ Make sure you're using the **App Password**, not your Gmail password
- ✅ Remove spaces from App Password: `abcd efgh ijkl mnop` → `abcdefghijklmnop`
- ✅ Regenerate App Password if needed

### "Can't create App Password"
- ✅ Make sure 2FA is enabled first
- ✅ Wait a few minutes after enabling 2FA
- ✅ Try signing out and back in

### "No email received"
- ✅ Check spam/junk folder
- ✅ Verify recipient email is correct
- ✅ Check logs: `cat logs/health_monitor.log | grep email`

### "SMTP connection failed"
- ✅ Check internet connection
- ✅ Verify port 587 is not blocked
- ✅ Try port 465 instead

---

## Cost Breakdown

### Gmail
- **Account**: FREE
- **SMTP**: FREE
- **Emails**: 500/day FREE
- **Storage**: 15GB FREE
- **Total Cost**: $0.00 forever

### Your Usage
- **Hourly checks**: 24 emails/day
- **With failures**: Maybe 30-40 emails/day
- **Well within**: 500/day limit
- **Cost**: $0.00

---

## Security Tips

### 1. Use Dedicated Account
✅ Create separate Gmail for monitoring
✅ Don't use personal email
✅ Example: `company-health-alerts@gmail.com`

### 2. Protect Credentials
✅ Never commit config.json to git
✅ Add to .gitignore
✅ Restrict file permissions:
```bash
chmod 600 config/config.json
```

### 3. Limit Recipients
✅ Only add necessary people
✅ Use team distribution lists
✅ Review regularly

---

## FAQ

**Q: Do I need a credit card?**
A: No! Gmail is completely free, no credit card needed.

**Q: Will it expire?**
A: No! Free Gmail accounts don't expire as long as you use them.

**Q: Can I use my existing Gmail?**
A: Yes, but it's better to create a dedicated account for monitoring.

**Q: What if I hit the 500/day limit?**
A: Very unlikely. Your monitor sends ~24 emails/day. Even with failures, you'll be well under the limit.

**Q: Is App Password safe?**
A: Yes! It's more secure than using your regular password. You can revoke it anytime.

**Q: Can I use a free email for production?**
A: Yes! Gmail's free tier is reliable enough for production monitoring. Many companies use it.

---

## Summary

**To get free SMTP credentials:**

1. **Go to**: https://accounts.google.com/signup
2. **Create**: Free Gmail account (2 min)
3. **Enable**: 2-Factor Authentication (2 min)
4. **Generate**: App Password (1 min)
5. **Update**: config/config.json
6. **Test**: python3 scripts/monitor.py

**Total time**: 5 minutes
**Total cost**: $0.00
**Emails per day**: 500 (free forever)

**You're all set!** 🎉

---

## Need Help?

If you get stuck:
1. Check the troubleshooting section above
2. Review logs: `cat logs/health_monitor.log`
3. Test SMTP manually: `python3 test_email.py` (if you create this test script)

**Remember**: Gmail is 100% free, no credit card required, and perfect for your health monitoring needs!