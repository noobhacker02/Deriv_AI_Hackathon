# 📝 COMMAND REFERENCE GUIDE

All commands you need for Deriv Regulatory Radar - copy and paste as needed!

---

## 🚀 INITIAL SETUP

### One-Command Setup (Automated)
```bash
python setup.py
```

### Manual Setup (Step by Step)
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create environment file
cp .env.example .env

# 3. Edit .env file (add your API keys)
nano .env    # or use your preferred editor

# 4. Create necessary directories
mkdir -p uploads rules_db static templates

# 5. Test the setup
python test_setup.py
```

---

## 🧪 TESTING LOCALLY

### Run the Application
```bash
python app.py
```

Then open: **http://localhost:5000**

### Run in Debug Mode
```bash
export FLASK_ENV=development
python app.py
```

### Test with Different Port
```bash
PORT=8000 python app.py
```

---

## 📦 GIT COMMANDS

### First Time Setup
```bash
# Initialize repository
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit - Deriv Regulatory Radar"

# Set main branch
git branch -M main

# Add GitHub remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/deriv-radar.git

# Push to GitHub
git push -u origin main
```

### Daily Workflow
```bash
# Check what changed
git status

# Stage all changes
git add .

# Commit with message
git commit -m "Your descriptive message here"

# Push to GitHub
git push
```

### Common Git Commands
```bash
# See commit history
git log --oneline

# See what changed (before committing)
git diff

# See what changed (specific file)
git diff filename.py

# Undo all local changes (CAREFUL!)
git reset --hard

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout main

# Pull latest changes
git pull

# Clone repository
git clone https://github.com/YOUR_USERNAME/deriv-radar.git
cd deriv-radar
```

---

## 🌐 GITHUB OPERATIONS

### Create New Repository on GitHub
```bash
# 1. Go to: https://github.com/new

# 2. Fill in:
#    - Repository name: deriv-radar
#    - Description: AI-powered DFSA compliance checker
#    - Public or Private: Your choice
#    - DO NOT add README (we have one)

# 3. Click "Create repository"

# 4. Connect local repo:
git remote add origin https://github.com/YOUR_USERNAME/deriv-radar.git
git push -u origin main
```

### Update Existing Repository
```bash
# After making changes locally:
git add .
git commit -m "Description of changes"
git push
```

### Download Your Code on Another Computer
```bash
git clone https://github.com/YOUR_USERNAME/deriv-radar.git
cd deriv-radar
cp .env.example .env
# Edit .env with your API keys
pip install -r requirements.txt
python app.py
```

---

## 🚢 RENDER DEPLOYMENT

### Deploy via Render Dashboard
**No commands needed!** Just:

1. Go to: https://dashboard.render.com
2. Click "New +" → "Web Service"
3. Connect GitHub
4. Select `deriv-radar` repository
5. Configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
6. Add environment variables (API keys)
7. Click "Create Web Service"

### Redeploy (After GitHub Push)
**Automatic!** Render redeploys automatically when you push to GitHub.

Manual redeploy:
1. Go to Render Dashboard
2. Click your service
3. Click "Manual Deploy" → "Deploy latest commit"

---

## 🔧 ENVIRONMENT VARIABLES

### Local (.env file)
```bash
# Create from template
cp .env.example .env

# Edit with nano
nano .env

# Edit with vim
vim .env

# Edit with VS Code
code .env
```

### On Render (Production)
**No commands - use dashboard:**

1. Go to Render Dashboard
2. Click your service
3. Go to "Environment" tab
4. Click "Add Environment Variable"
5. Add key-value pairs
6. Click "Save Changes"

---

## 🧹 CLEANUP COMMANDS

### Clean Python Cache
```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

### Clean Uploaded Files
```bash
rm -rf uploads/*
rm -rf rules_db/*.json
```

### Reset Git (Start Fresh)
```bash
# CAREFUL: This deletes all git history!
rm -rf .git
git init
git add .
git commit -m "Fresh start"
```

---

## 🐍 PYTHON/PIP COMMANDS

### Check Python Version
```bash
python --version
python3 --version
```

### Check Installed Packages
```bash
pip list
pip show Flask
```

### Install Specific Package
```bash
pip install package-name
```

### Upgrade Package
```bash
pip install --upgrade package-name
```

### Install from requirements.txt
```bash
pip install -r requirements.txt
```

### Create Virtual Environment (Optional)
```bash
# Create venv
python -m venv venv

# Activate (Mac/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Deactivate
deactivate
```

---

## 🔍 DEBUGGING COMMANDS

### Check if Port is in Use
```bash
# Mac/Linux
lsof -i :5000

# Windows
netstat -ano | findstr :5000
```

### Kill Process on Port
```bash
# Mac/Linux
kill -9 $(lsof -t -i:5000)

# Windows
# Find PID from netstat command, then:
taskkill /PID <pid_number> /F
```

### View Logs (Render)
**No command - use dashboard:**
1. Go to Render Dashboard
2. Click your service
3. Click "Logs" tab

### Test API Endpoint
```bash
# Health check
curl http://localhost:5000/api/health

# On Render
curl https://your-app.onrender.com/api/health

# Get rules
curl http://localhost:5000/api/get-rules
```

---

## 📊 MONITORING

### Check if Server is Running
```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "3.1",
  "timestamp": "2026-02-07T..."
}
```

### Monitor Server Logs (Local)
```bash
# Run app with logging
python app.py 2>&1 | tee app.log

# View logs in real-time
tail -f app.log
```

---

## 🆘 COMMON FIXES

### "Command not found: python"
```bash
# Try:
python3 app.py
# or
py app.py
```

### "Module not found"
```bash
pip install -r requirements.txt
```

### "Port already in use"
```bash
# Use different port
PORT=8000 python app.py
```

### "Permission denied"
```bash
# Mac/Linux - make executable
chmod +x app.py

# Then run
./app.py
```

### ".env file not found"
```bash
cp .env.example .env
# Then edit .env with your API keys
```

### "Git push rejected"
```bash
# Pull first, then push
git pull --rebase
git push
```

---

## 🔐 SECURITY CHECKS

### Verify .env is Not Committed
```bash
# Should return nothing
git log --all --full-history -- .env

# Check .gitignore
cat .gitignore | grep .env
```

### Check for Sensitive Data
```bash
# Search for API keys in code
grep -r "AIza" .
grep -r "API_KEY" . --exclude-dir=.git
```

---

## 📱 SHARING & COLLABORATION

### Share Repository Access
```bash
# On GitHub:
# Settings → Collaborators → Add people
```

### Clone Shared Repository
```bash
git clone https://github.com/USERNAME/deriv-radar.git
cd deriv-radar
cp .env.example .env
# Get API keys from team
pip install -r requirements.txt
python app.py
```

---

## 🎯 QUICK WORKFLOW REFERENCE

### Daily Development Cycle
```bash
# 1. Make changes in your code editor

# 2. Test locally
python app.py

# 3. Check what changed
git status

# 4. Stage and commit
git add .
git commit -m "Added new feature X"

# 5. Push to GitHub (triggers auto-deploy on Render)
git push

# 6. Verify deployment on Render
# Check dashboard logs
```

---

## 🚀 SHORTCUTS

### Create Alias (Optional)
```bash
# Add to ~/.bashrc or ~/.zshrc

alias radar='python app.py'
alias radar-test='python test_setup.py'
alias radar-push='git add . && git commit -m "Update" && git push'

# Then use:
radar              # Start server
radar-test         # Run tests
radar-push         # Quick git push
```

---

## 📖 HELP COMMANDS

### Get Help
```bash
# Python help
python --help

# Git help
git --help
git commit --help

# Pip help
pip --help

# Flask help
flask --help
```

---

## ✅ PRE-DEPLOYMENT CHECKLIST COMMANDS

Run these before deploying:

```bash
# 1. Test all components
python test_setup.py

# 2. Verify git status
git status

# 3. Check .gitignore
cat .gitignore

# 4. Verify .env not committed
git log --all -- .env

# 5. Test locally
python app.py
# Open http://localhost:5000 and test all features

# 6. Commit and push
git add .
git commit -m "Ready for deployment"
git push
```

---

**📝 Keep this file bookmarked for quick reference!**
