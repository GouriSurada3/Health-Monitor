# Push Health Monitor to GitHub/GitLab

This guide explains how to push your local health-monitor project to a new remote Git repository.

## Prerequisites

Before you begin, ensure you have:

- ✅ Git installed on your computer
- ✅ A GitHub, GitLab, or Bitbucket account
- ✅ Personal Access Token (PAT) for authentication
  - GitHub: Settings → Developer settings → Personal access tokens
  - GitLab: User Settings → Access Tokens

## Step-by-Step Guide

### 1. Initialize Local Git Repository

Navigate to your project directory and initialize Git:

```bash
cd /opt/health-monitor

# Initialize Git repository
git init

# Check status
git status
```

### 2. Create .gitignore File

Create a `.gitignore` file to exclude sensitive and unnecessary files:

```bash
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Logs
logs/*.log
logs/*.log.*
*.log

# Configuration (contains sensitive data)
config/config.json

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Temporary files
*.tmp
*.bak
EOF
```

### 3. Stage and Commit Files

Add all files and create your first commit:

```bash
# Stage all files
git add .

# Create initial commit
git commit -m "Initial commit: Health monitoring system with unified endpoint support"
```

### 4. Create Remote Repository

#### On GitHub:

1. Go to https://github.com/new
2. Enter repository name: `health-monitor`
3. Add description: "Automated health monitoring system for microservices"
4. **Important**: Do NOT initialize with README, .gitignore, or license
5. Click "Create repository"

#### On GitLab:

1. Go to https://gitlab.com/projects/new
2. Enter project name: `health-monitor`
3. Set visibility level (Private/Public)
4. **Important**: Uncheck "Initialize repository with a README"
5. Click "Create project"

### 5. Add Remote URL

Copy the repository URL from the quick setup page and add it as remote:

```bash
# For GitHub
git remote add origin https://github.com/YOUR_USERNAME/health-monitor.git

# For GitLab
git remote add origin https://gitlab.com/YOUR_USERNAME/health-monitor.git

# Verify remote was added
git remote -v
```

### 6. Push to Remote Repository

Push your code to the remote repository:

```bash
# Push to main branch and set upstream
git push -u origin main

# If your default branch is 'master', use:
# git push -u origin master
```

**Note**: You'll be prompted for:
- Username: Your GitHub/GitLab username
- Password: Your Personal Access Token (NOT your account password)

### 7. Verify Upload

Refresh your repository page on GitHub/GitLab. You should see all your files!

## Creating a Personal Access Token

### GitHub:

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name: "Health Monitor"
4. Select scopes: `repo` (full control of private repositories)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again!)

### GitLab:

1. Go to: https://gitlab.com/-/profile/personal_access_tokens
2. Enter token name: "Health Monitor"
3. Select scopes: `write_repository`, `read_repository`
4. Click "Create personal access token"
5. **Copy the token immediately**

## Protecting Sensitive Data

### Important Files to Keep Private:

Your `.gitignore` already excludes:
- `config/config.json` - Contains email credentials and API URLs
- `logs/*.log` - Contains execution logs
- `venv/` - Virtual environment

### Create Template Config:

```bash
# Create a template without sensitive data
cp config/config.json config/config.json.template

# Edit template to remove sensitive values
nano config/config.json.template
```

Replace actual values with placeholders:
```json
{
  "health_endpoint": {
    "url": "http://your-server:port/health",
    "timeout": 15
  },
  "incident_api": {
    "url": "http://your-incident-api/webhook/...",
    "timeout": 15
  },
  "email": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "sender_email": "your-email@gmail.com",
    "sender_password": "your-app-password",
    "recipients": ["recipient@example.com"]
  }
}
```

Then commit the template:
```bash
git add config/config.json.template
git commit -m "Add configuration template"
git push
```

## Future Updates

After making changes to your code:

```bash
# Check what changed
git status

# Stage changes
git add .

# Commit with descriptive message
git commit -m "Fix: Update logger to show IST timezone"

# Push to remote
git push
```

## Common Issues

### Issue: "fatal: remote origin already exists"

**Solution**:
```bash
# Remove existing remote
git remote remove origin

# Add correct remote
git remote add origin https://github.com/YOUR_USERNAME/health-monitor.git
```

### Issue: "Authentication failed"

**Solution**:
- Make sure you're using Personal Access Token, not your password
- Verify token has correct permissions
- Generate a new token if needed

### Issue: "Updates were rejected"

**Solution**:
```bash
# Pull latest changes first
git pull origin main --rebase

# Then push
git push origin main
```

### Issue: "Branch 'main' does not exist"

**Solution**:
```bash
# Check your current branch
git branch

# If it's 'master', rename to 'main'
git branch -M main

# Then push
git push -u origin main
```

## Clone Repository on Another Machine

To set up the health monitor on another server:

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/health-monitor.git

# Navigate to directory
cd health-monitor

# Copy template and configure
cp config/config.json.template config/config.json
nano config/config.json  # Add your actual credentials

# Run setup
bash setup.sh

# Set up cron
bash setup_cron.sh
```

## Best Practices

### 1. Never Commit Sensitive Data
- ✅ Use `.gitignore` to exclude config files with credentials
- ✅ Use environment variables for sensitive data
- ✅ Use config templates with placeholders

### 2. Write Meaningful Commit Messages
```bash
# Good commit messages
git commit -m "Add: IST timezone support for logs and emails"
git commit -m "Fix: Prevent log file overwriting on each run"
git commit -m "Update: Add retry logic for health endpoint"

# Bad commit messages
git commit -m "update"
git commit -m "fix bug"
git commit -m "changes"
```

### 3. Commit Often
- Commit after completing each feature
- Commit before making major changes
- Push regularly to keep remote updated

### 4. Use Branches for Features
```bash
# Create feature branch
git checkout -b feature/add-slack-notifications

# Make changes and commit
git add .
git commit -m "Add Slack notification support"

# Push feature branch
git push -u origin feature/add-slack-notifications

# Merge to main when ready
git checkout main
git merge feature/add-slack-notifications
git push
```

## Repository Structure

Your repository will look like:
```
health-monitor/
├── .gitignore
├── README.md
├── QUICKSTART.md
├── CONFIGURATION_GUIDE.md
├── FREE_EMAIL_SETUP.md
├── CRON_TROUBLESHOOTING.md
├── GIT_SETUP.md (this file)
├── requirements.txt
├── setup.sh
├── setup_cron.sh
├── test_health_endpoint.py
├── config/
│   └── config.json.template
├── scripts/
│   ├── monitor.py
│   ├── health_checker.py
│   ├── incident_verifier.py
│   ├── email_alerter.py
│   └── logger.py
└── logs/ (excluded from Git)
```

## Summary

**Quick Commands**:
```bash
# Initial setup
cd /opt/health-monitor
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/health-monitor.git
git push -u origin main

# Future updates
git add .
git commit -m "Your commit message"
git push
```

**Remember**:
- ✅ Use Personal Access Token for authentication
- ✅ Never commit `config/config.json` with real credentials
- ✅ Keep `.gitignore` updated
- ✅ Write clear commit messages
- ✅ Push regularly to keep backup

Your health monitoring system is now safely backed up and version controlled! 🎉