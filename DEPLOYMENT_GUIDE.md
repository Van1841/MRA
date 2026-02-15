# 🚀 BACKEND DEPLOYMENT ON RENDER.COM

## Step 1: Create Render Account
1. Go to https://render.com
2. Sign up with GitHub
3. Click "New +" → "Web Service"

## Step 2: Deploy Backend
1. Select "Build and deploy from a Git repository"
2. Click "Public Git repository"
3. Paste: `YOUR_GITHUB_REPO_URL`
4. Click "Connect"

## Step 3: Configure
- **Name:** medical-analyzer-api
- **Environment:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`
- **Plan:** Free

## Step 4: Deploy
Click "Create Web Service"

Wait 5-10 minutes for deployment.

## Step 5: Get API URL
After deployment, you'll get a URL like:
```
https://medical-analyzer-api.onrender.com
```

**COPY THIS URL!** You'll need it for the frontend.

## Step 6: Test API
Visit: `https://medical-analyzer-api.onrender.com/health`

Should show: `{"status": "healthy"}`

---

# IMPORTANT FILES:
- app.py - Main Flask application
- requirements.txt - Python dependencies
- Procfile - Tells Render how to run
- model/risk_model.pkl - ML model (994 KB)

---

# TROUBLESHOOTING:
- If build fails: Check requirements.txt versions
- If model not found: Ensure model/ folder exists
- If CORS error: Check CORS(app) in app.py
