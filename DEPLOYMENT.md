# 🚀 Deployment Guide for ParrotVision

This guide covers deployment options for the Parrot Species Detection web application.

---

## Quick Deployment Options

### 1. **Render.com** (Recommended - Free Tier Available) ⭐

**Pros:**
- Free tier available
- Easy GitHub integration
- Auto-deploys on push
- No credit card required initially

**Steps:**

1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "Create New Service" → "Web Service"
4. Connect your GitHub account and select `parrotvision` repository
5. Fill in the details:
   - **Name:** `parrotvision`
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
6. Click "Create Web Service"
7. Your app will deploy automatically!

**Your app will be live at:** `https://parrotvision-[random].onrender.com`

---

### 2. **Railway.app** (Free with Usage Limits)

**Pros:**
- Simple interface
- Free $5 credit per month
- GitHub integration
- Easy to use

**Steps:**

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select `parrotvision` repository
5. Railway auto-detects Flask and deploys automatically
6. View your deployment URL in the Railway dashboard

---

### 3. **Heroku** (Paid - $7/month minimum)

**Note:** Free tier was discontinued, but it's still a popular option.

**Steps:**

1. Install Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli
2. Login: `heroku login`
3. Create app: `heroku create parrotvision`
4. Deploy: `git push heroku main`
5. View logs: `heroku logs --tail`

---

### 4. **PythonAnywhere** (Free & Paid Tiers)

**Pros:**
- Beginner-friendly
- No terminal needed
- Free plan available

**Steps:**

1. Go to [pythonanywhere.com](https://www.pythonanywhere.com)
2. Create account
3. Upload your code via GitHub or manually
4. Configure Flask app in "Web" section
5. Reload and access your site

---

### 5. **AWS / Google Cloud / Azure** (Pay-as-you-go)

For production-scale deployment:
- Use Docker containerization
- Deploy to AWS ECS, Google Cloud Run, or Azure Container Instances
- Cost varies based on usage

---

## Environment Variables

Create a `.env` file for sensitive data (don't commit to GitHub):

```
FLASK_ENV=production
FLASK_DEBUG=false
```

---

## Important Notes

⚠️ **Model File Size**: The `best.pt` file (~25 MB) is large. Some free tiers might:
- Have upload size limits
- Require you to download the model on first run
- Need separate storage solution (S3, Google Cloud Storage)

**Solution:** Add model download logic to `app.py`:

```python
import os
import requests

def download_model():
    if not os.path.exists("best.pt"):
        print("Downloading YOLOv8n model...")
        # Add download logic here
        pass
```

---

## Recommended: Render.com Deployment

```bash
# Push code to GitHub
git push origin main

# Visit render.com and link your GitHub repository
# Your app will deploy automatically!

# Monitor logs in Render dashboard
```

**Cost:** Free (within limits), then ~$10-12/month for full service

---

## Testing Deployment Locally

Before deploying, test production mode:

```bash
pip install gunicorn
gunicorn app:app
```

Visit: http://localhost:8000

---

## Troubleshooting

**Build Fails:** Check `requirements.txt` - ensure all versions are compatible
**App Crashes:** Check deployment logs for Python errors
**Camera Not Working:** Browser permissions may be restricted on deployment
**Model Download Slow:** Consider pre-uploading model to cloud storage

---

## Next Steps

1. ✅ Push to GitHub (already done!)
2. 🚀 Deploy to Render.com (recommended)
3. 🔗 Get your live URL
4. 🧪 Test upload & camera features
5. 📊 Monitor performance

---

**Need Help?** Check the deployment platform's documentation or open an issue on GitHub.
