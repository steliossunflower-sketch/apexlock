# ApexLock Deployment Guide

## 1. Push to GitHub

### Option A: Use the batch script (Windows)

1. Create a new repo on GitHub: https://github.com/new  
   - Name: `apexlock`  
   - Do NOT add README, .gitignore, or license  
2. Double-click `push_to_github.bat`  
3. Paste your repo URL when prompted (e.g. `https://github.com/yourusername/apexlock.git`)

### Option B: Manual commands

```bash
cd apexlock
git remote add origin https://github.com/YOUR_USERNAME/apexlock.git
git push -u origin main
```

---

## 2. Deploy on Streamlit Cloud

1. Go to **[share.streamlit.io](https://share.streamlit.io)**
2. Sign in with GitHub
3. Click **New app**
4. Configure:
   - **Repository:** your-username/apexlock
   - **Branch:** main
   - **Main file path:** `apexlock/ui/app.py`
5. Click **Advanced settings**
6. Add **Secrets** (required for claim generation):
   ```toml
   OPENAI_API_KEY = "sk-your-openai-key"
   ```
7. Click **Deploy**

---

## 3. Streamlit Cloud Secrets

In your app → **Settings** → **Secrets**, add:

```toml
OPENAI_API_KEY = "sk-your-key"
```

---

## 4. Notes

- The app uses `requirements.txt` from the repo root
- First deployment may take 5–10 minutes (model downloads)
- Free tier has resource limits; heavy use may require upgrading
