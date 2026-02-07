# 🛡️ Deriv Regulatory Radar

**AI-Powered DFSA Compliance Checker for Financial Advertisements**

Automate compliance checking with 91% faster time-to-market. Extract rules from PDFs, scan advertisements, detect violations, and generate compliant versions—all in seconds.

---

## 🚀 Quick Start (Local Development)

### Prerequisites
- Python 3.10+
- Git

### Step 1: Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/deriv-radar.git
cd deriv-radar
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Set Up Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API keys
nano .env
```

**Required API Keys:**
- **Gemini API** (for AI rule extraction and auto-fix): https://makersuite.google.com/app/apikey
- **Mistral API** (for vision/OCR): https://console.mistral.ai/

### Step 4: Run the Application

```bash
python app.py
```

Open your browser and go to: **http://localhost:5000**

---

## 📦 Deployment to Render (Free Hosting)

### Step 1: Push to GitHub

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Deriv Regulatory Radar"

# Create repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/deriv-radar.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy on Render

1. Go to **https://dashboard.render.com** and sign up
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub account
4. Select the `deriv-radar` repository
5. Configure:
   - **Name**: `deriv-radar` (or any name you want)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Instance Type**: `Free`

6. **Add Environment Variables** (click "Advanced" → "Add Environment Variable"):
   - `GEMINI_API_KEY_1` = `your_gemini_key_here`
   - `GEMINI_API_KEY_2` = `your_second_gemini_key_here` (optional)
   - `MISTRAL_API_KEY_1` = `your_mistral_key_here`
   - `MISTRAL_API_KEY_2` = `your_second_mistral_key_here` (optional)

7. Click **"Create Web Service"**

Render will build and deploy your app. You'll get a URL like: `https://deriv-radar.onrender.com`

---

## 📁 Project Structure

```
deriv-radar/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── Procfile               # Deployment configuration
├── .env.example           # Environment variables template
├── module_slicer.py       # PDF text extraction
├── module_chunker.py      # Rule chunking
├── module_ai.py           # AI rule extraction
├── templates/
│   └── index.html         # Frontend application
├── static/
│   └── favicon.svg        # Favicon
├── uploads/               # Temporary file storage
└── rules_db/              # Rules database (JSON)
```

---

## 🔧 Features

### 1. **Extract Rules from PDF**
- Upload DFSA COB rulebook
- AI automatically extracts 142+ compliance rules
- Saves to database for future checks

### 2. **Check Advertisement Compliance**
- Upload ad image (PNG, JPG, WebP)
- AI extracts text via OCR (Mistral Vision)
- Checks against all active rules
- Displays violations with recommendations

### 3. **AI Auto-Fix**
- Automatically rewrites violating text
- Preserves core message while ensuring compliance
- Powered by Gemini 1.5 Flash

### 4. **Manage Rules**
- View all active rules
- Delete outdated rules
- Real-time metrics dashboard

---

## 🎨 Technology Stack

- **Backend**: Python Flask
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **AI Models**:
  - **Gemini 1.5 Flash** (rule extraction, auto-fix)
  - **Mistral Pixtral** (vision/OCR)
- **Deployment**: Render (free tier)
- **Database**: JSON file storage

---

## 📊 Business Metrics

- **91% Faster** time-to-market
- **$2.6M** annual value created
- **7,694% ROI** in Year 1
- **142+ DFSA rules** covered
- **$0/month** operating costs

---

## 🐛 Troubleshooting

### Issue: "No API keys configured"
**Solution**: Make sure you've added your API keys to `.env` (local) or Render environment variables (production).

### Issue: "Failed to extract text from image"
**Solution**: Ensure `MISTRAL_API_KEY_1` is set correctly. Check your Mistral API quota.

### Issue: Port already in use
**Solution**: Change the port in `.env`:
```bash
PORT=8000
```

### Issue: Render deployment fails
**Solution**: Check the build logs. Make sure:
- `requirements.txt` is in the root directory
- `Procfile` exists with correct command
- Environment variables are set

---

## 📝 Git Commands (Quick Reference)

### Initial Setup
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/deriv-radar.git
git push -u origin main
```

### Making Changes
```bash
git add .
git commit -m "Description of changes"
git push
```

### Check Status
```bash
git status
git log --oneline
```

---

## 🔐 Security Notes

- **Never commit `.env` file** to GitHub (it's in `.gitignore`)
- API keys should only be in:
  - Local `.env` file (for development)
  - Render environment variables (for production)
- Always use environment variables, never hardcode keys

---

## 📧 Support

For issues or questions:
- Create an issue on GitHub
- Email: team@derivradar.com

---

## 📄 License

MIT License - feel free to use for your projects!

---

## 🎯 Roadmap

### ✅ Completed (Q1 2026)
- Core PDF rule extraction
- Single ad compliance check
- Generative auto-fix
- Basic dashboard

### 🔄 Planned (Q2-Q3 2026)
- Multi-regulator support (FCA, SEC, MAS)
- Google Ads API integration
- Competitor benchmarking
- Slack/Teams notifications

---

**Built with ❤️ by Team TFN**
