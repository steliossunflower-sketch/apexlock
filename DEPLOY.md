# ApexLock Deployment Guide

## Streamlit Cloud Deployment

### 1. Push to GitHub

```bash
cd apexlock
git init
git add .
git commit -m "Initial commit: ApexLock verification layer"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/apexlock.git
git push -u origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click **New app**
4. Set:
   - **Repository:** your-username/apexlock
   - **Branch:** main
   - **Main file path:** `apexlock/ui/app.py`
5. Click **Advanced settings** and add secrets:
   ```
   OPENAI_API_KEY = "sk-your-key"
   ```
6. Click **Deploy**

### 3. Secrets (Streamlit Cloud)

Add in **Settings → Secrets**:

```toml
OPENAI_API_KEY = "sk-your-openai-key"
```

### 4. Requirements

Streamlit Cloud uses `requirements.txt` from the repo root. Ensure all dependencies are listed.
