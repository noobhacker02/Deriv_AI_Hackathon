# 🚀 COMPLETE DEPLOYMENT GUIDE

This guide will walk you through deploying Deriv Regulatory Radar from scratch.

---

## ✅ PART 1: TEST LOCALLY (5 minutes)

### Step 1: Get Your API Keys

**Gemini API Key:**
1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key (starts with `AIza...`)

**Mistral API Key:**
1. Go to: https://console.mistral.ai/
2. Sign up / Log in
3. Go to "API Keys" section
4. Create a new key
5. Copy the key

### Step 2: Set Up Locally

Open terminal and run these commands **one by one**:

```bash
# Navigate to your project folder
cd /path/to/your/deriv-radar

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env file (use nano, vim, or any text editor)
nano .env
```

In the .env file, paste your keys:
```
GEMINI_API_KEY_1=AIza_your_actual_key_here
MISTRAL_API_KEY_1=your_actual_mistral_key_here
```

Save and exit (Ctrl+X, then Y, then Enter if using nano)

### Step 3: Test the App

```bash
# Run the application
python app.py
```

You should see:
```
✓ Gemini API configured
✓ Mistral Vision API configured
Starting server on http://localhost:5000
```

Open browser: **http://localhost:5000**

**Test it:**
1. Click "Extract Rules" tab
2. Upload a PDF (if you have one)
3. Click "Check Advertisement" tab
4. Upload an image
5. Check if violations are detected

If everything works, **press Ctrl+C** to stop the server. Now let's deploy!

---

## 🌐 PART 2: DEPLOY TO RENDER (10 minutes)

### Step 1: Push to GitHub

**First time setup:**

```bash
# Make sure you're in the project directory
cd /path/to/your/deriv-radar

# Initialize git
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit - Deriv Regulatory Radar"

# Create a new repository on GitHub (open browser):
# Go to: https://github.com/new
# Repository name: deriv-radar
# Make it public or private (your choice)
# DO NOT add README (we already have one)
# Click "Create repository"

# After creating on GitHub, link your local repo:
git remote add origin https://github.com/YOUR_USERNAME/deriv-radar.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**Making updates later:**

```bash
# After making changes to code:
git add .
git commit -m "Describe what you changed"
git push
```

### Step 2: Deploy on Render

1. **Go to Render**: https://dashboard.render.com/register

2. **Sign up** using GitHub (easiest way)

3. **Create Web Service**:
   - Click "New +" (top right)
   - Select "Web Service"

4. **Connect Repository**:
   - Click "Connect account" to link GitHub
   - Find and select `deriv-radar` repository
   - Click "Connect"

5. **Configure Service**:
   Fill in these fields:
   
   | Field | Value |
   |-------|-------|
   | **Name** | `deriv-radar` (or any name you like) |
   | **Runtime** | `Python 3` |
   | **Build Command** | `pip install -r requirements.txt` |
   | **Start Command** | `gunicorn app:app --bind 0.0.0.0:$PORT` |
   | **Instance Type** | `Free` |

6. **Add Environment Variables**:
   
   Scroll down to "Environment Variables" section
   
   Click "Add Environment Variable" and add these **one by one**:
   
   | Key | Value |
   |-----|-------|
   | `GEMINI_API_KEY_1` | `AIza_your_actual_gemini_key` |
   | `MISTRAL_API_KEY_1` | `your_actual_mistral_key` |
   
   (Optional: add `_2` keys if you have backup keys)

7. **Deploy**:
   - Click "Create Web Service"
   - Wait 2-3 minutes for build to complete
   - Watch the logs - you'll see:
     - Installing dependencies...
     - Building...
     - Starting server...
     - ✅ Service is live!

8. **Get Your URL**:
   - Top of the page shows your URL: `https://deriv-radar.onrender.com`
   - Click it to open your live app!

---

## 🎯 PART 3: VERIFY DEPLOYMENT

### Test Your Live App:

1. Open your Render URL (e.g., `https://deriv-radar.onrender.com`)

2. **Test Extract Rules**:
   - Click "Extract Rules" tab
   - Upload a PDF
   - Should extract rules successfully

3. **Test Check Ad**:
   - Click "Check Advertisement" tab
   - Upload an ad image
   - Should detect violations

4. **Check Metrics**:
   - Top dashboard should show active rules count
   - Check count should increment

If all tests pass: **🎉 YOU'RE LIVE!**

---

## 🔧 PART 4: MAKING UPDATES

### When You Make Code Changes:

```bash
# 1. Make your changes in code editor

# 2. Test locally first:
python app.py
# Open http://localhost:5000 and verify changes work

# 3. Commit and push to GitHub:
git add .
git commit -m "Description of what you changed"
git push

# 4. Render will automatically redeploy!
# (Check Render dashboard logs to see deployment progress)
```

### To Update Environment Variables on Render:

1. Go to Render Dashboard
2. Click on your `deriv-radar` service
3. Go to "Environment" tab
4. Edit or add variables
5. Click "Save Changes"
6. Service will automatically restart

---

## 📊 MONITORING YOUR APP

### Check Logs on Render:

1. Go to Render Dashboard
2. Click your service
3. Click "Logs" tab
4. See real-time logs of requests and errors

### Check if Service is Running:

Visit: `https://your-app-name.onrender.com/api/health`

Should show:
```json
{
  "status": "healthy",
  "version": "3.1",
  "timestamp": "2026-02-07T..."
}
```

---

## ⚠️ TROUBLESHOOTING

### Issue: "Build failed"
**Check**:
- Is `requirements.txt` in the root directory?
- Is `Procfile` in the root directory?
- Check build logs for specific error

**Fix**: Make sure both files exist, then push again

---

### Issue: "Application error"
**Check**:
- Environment variables set correctly?
- API keys valid?

**Fix**: 
1. Go to Render → Environment tab
2. Verify all keys are correct (no extra spaces)
3. Save changes (service will restart)

---

### Issue: "Service unavailable"
**Reason**: Free tier services sleep after 15 minutes of inactivity

**Solution**: This is normal! First request will take 30-60 seconds to wake up. Subsequent requests will be fast.

**To prevent sleep**: Upgrade to paid tier ($7/month)

---

### Issue: "API quota exceeded"
**Reason**: Free API tiers have limits

**Solution**:
1. Check your API usage on provider dashboards
2. Add second set of keys (`_KEY_2` variables)
3. App will automatically rotate between keys

---

## 🎓 GIT COMMANDS REFERENCE

### Basic Workflow:
```bash
git status                    # See what changed
git add .                     # Stage all changes
git commit -m "message"       # Commit with message
git push                      # Push to GitHub
```

### Undo Changes:
```bash
git reset --hard              # Discard all local changes
git pull                      # Get latest from GitHub
```

### See History:
```bash
git log --oneline             # See commit history
git diff                      # See what changed
```

---

## 🔐 SECURITY CHECKLIST

✅ `.env` file is in `.gitignore` (never committed)  
✅ API keys only in Render environment variables  
✅ No hardcoded secrets in code  
✅ `.gitignore` includes sensitive folders  

**To verify nothing sensitive is committed:**
```bash
git log --all --full-history -- .env
# Should show nothing
```

---

## 📱 SHARING YOUR APP

### Custom Domain (Optional):

1. Buy domain (e.g., from Namecheap)
2. In Render: Settings → Custom Domain
3. Add your domain
4. Update DNS records as shown
5. Wait 10-60 minutes for propagation

### Share URL:

Just give people your Render URL:
```
https://deriv-radar.onrender.com
```

Or create a short link:
```
https://bit.ly/deriv-radar
```

---

## 🚀 NEXT STEPS

1. **Test thoroughly** - Try all features
2. **Monitor usage** - Check Render logs daily
3. **Backup rules** - Download rules JSON periodically
4. **Scale up** - When you hit limits, upgrade to paid tier
5. **Add features** - Multi-regulator support, API integrations

---

## 📞 GETTING HELP

**Render Support**: https://render.com/docs  
**GitHub Issues**: Create issue in your repo  
**Community**: Stack Overflow (tag: flask, python)  

---

## ✅ DEPLOYMENT CHECKLIST

Before going live:

- [ ] Local testing passed
- [ ] All dependencies in `requirements.txt`
- [ ] `.env` not committed (check with `git status`)
- [ ] Pushed to GitHub successfully
- [ ] Render service created
- [ ] Environment variables set on Render
- [ ] Build completed successfully
- [ ] Health check endpoint works
- [ ] All features tested on live URL
- [ ] Logs show no errors
- [ ] Custom domain configured (if applicable)

---

**🎉 Congratulations! Your app is now live and accessible worldwide!**
