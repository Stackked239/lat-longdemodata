# 🚀 Cloud Deployment Guide

Your Demographics API is ready to deploy! Choose one of these free options:

---

## Option 1: Render.com ⭐ RECOMMENDED (Easiest)

### Prerequisites
- GitHub account
- Render.com account (free)

### Steps

**1. Push to GitHub:**
```bash
# Create a new repository on GitHub.com
# Then run:
cd /Users/austinwarren/Downloads/geocode
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

**2. Deploy on Render:**
- Go to https://render.com and sign up
- Click **"New +"** → **"Web Service"**
- Click **"Connect GitHub"** and authorize Render
- Select your repository
- Configure the service:
  - **Name**: `demographics-api` (or any name you want)
  - **Region**: Choose closest to you
  - **Branch**: `main`
  - **Runtime**: `Python 3`
  - **Build Command**: `pip install -r requirements.txt`
  - **Start Command**: `python radius_api.py`
  - **Instance Type**: `Free`

**⚠️ Required: Add the Census API key**

The US Census data API now requires a free API key. Without it, every request
returns `"success": false`.

1. Get a free key (takes ~1 min): https://api.census.gov/data/key_signup.html
2. In Render → your service → **Environment** → **Add Environment Variable**:
   - **Key**: `CENSUS_API_KEY`
   - **Value**: *(the key from your email)*
3. Save — Render redeploys automatically.

**3. Wait for deployment** (2-3 minutes)

**4. Your API is live!**
```
https://demographics-api-XXXXX.onrender.com
```

**5. Test it:**
```
https://demographics-api-XXXXX.onrender.com/demographics?lat=28.5383&lon=-81.5317&radius=3
```

### ⚠️ Important Notes
- First request takes 30-60 seconds (cold start on free tier)
- Subsequent requests are fast (2-3 seconds)
- Goes to sleep after 15 minutes of inactivity

---

## Option 2: Railway.app 🚂 (Very Easy)

### Steps

**1. Push to GitHub** (same as above)

**2. Deploy on Railway:**
- Go to https://railway.app and sign up
- Click **"New Project"** → **"Deploy from GitHub repo"**
- Authorize GitHub and select your repository
- Railway auto-detects Python and deploys!

**3. Add environment variable:**
- Click on your service
- Go to **Variables** tab
- Add: `PORT` = `5000`

**4. Generate public domain:**
- Go to **Settings**
- Click **"Generate Domain"**
- Your API is live!

**5. Your API URL:**
```
https://YOUR-PROJECT.up.railway.app/demographics?lat=28.5383&lon=-81.5317&radius=3
```

---

## Option 3: Fly.io 🪰 (Free with CLI)

### Prerequisites
- Fly.io account (free)
- Fly CLI installed

**1. Install Fly CLI:**
```bash
# macOS
brew install flyctl

# Or via curl
curl -L https://fly.io/install.sh | sh
```

**2. Login:**
```bash
flyctl auth login
```

**3. Deploy:**
```bash
cd /Users/austinwarren/Downloads/geocode

# Create app
flyctl launch --name demographics-api --no-deploy

# Deploy
flyctl deploy
```

**4. Your API is live:**
```
https://demographics-api.fly.dev/demographics?lat=28.5383&lon=-81.5317&radius=3
```

---

## 🔧 Using Your Cloud API in Retool

Once deployed, update your Retool configuration:

### Base URL:
```
https://YOUR-APP-URL.onrender.com
```
*(Replace with your actual URL)*

### Query Configuration:
```javascript
{
  "lat": {{ yourLatVariable }},
  "lon": {{ yourLonVariable }},
  "radius": 3
}
```

### Full Example URL:
```
https://demographics-api-xxxxx.onrender.com/demographics?lat={{lat}}&lon={{lon}}&radius=3
```

---

## 📊 Comparison

| Platform | Speed | Setup Time | Cold Start | Best For |
|----------|-------|------------|------------|----------|
| **Render** | ⭐⭐⭐ | 5 min | 30-60s | Beginners |
| **Railway** | ⭐⭐⭐⭐ | 3 min | ~10s | Easy + Fast |
| **Fly.io** | ⭐⭐⭐⭐⭐ | 5 min | ~5s | Performance |

---

## 🧪 Testing Your Deployment

After deployment, test these endpoints:

**Health Check:**
```
https://YOUR-URL/health
```

**API Root:**
```
https://YOUR-URL/
```

**Demographics Query:**
```
https://YOUR-URL/demographics?lat=28.5383&lon=-81.5317&radius=3
```

**Different Location:**
```
https://YOUR-URL/demographics?lat=40.7128&lon=-74.0060&radius=5
```

---

## 🐛 Troubleshooting

### "Application Error" on first request
- **Cause**: Cold start (free tier spins down after inactivity)
- **Solution**: Wait 30-60 seconds and try again

### "Port already in use"
- **Cause**: Local development issue
- **Solution**: This doesn't affect cloud deployment

### API returns 500 error
- **Check logs**: Each platform has a logs viewer
- **Common issue**: Missing dependencies (already fixed in requirements.txt)

### API returns `{"success": false, "error": "...CENSUS_API_KEY..."}`
- **Cause**: The Census data API now requires a free API key, and the
  `CENSUS_API_KEY` environment variable is not set (or is invalid).
- **Solution**: Sign up at https://api.census.gov/data/key_signup.html and add
  `CENSUS_API_KEY` to your service's environment variables, then redeploy.

---

## 💰 Cost Breakdown

All options are **100% FREE** for this API:
- ✅ Render: Free tier includes 750 hours/month
- ✅ Railway: $5 credit/month (enough for this API)
- ✅ Fly.io: Free tier includes 3 shared VMs

**Your API usage** is well within all free tiers!

---

## 🔒 Security Notes

For production use, consider:
1. **Rate limiting** (prevent abuse)
2. **API keys** (control access)
3. **CORS configuration** (if calling from browser)
4. **HTTPS** (all platforms provide this by default)

---

## 📈 Next Steps

1. ✅ Deploy to your chosen platform
2. ✅ Test the API with curl or Postman
3. ✅ Update Retool to use the cloud URL
4. ✅ Monitor usage in platform dashboard
5. 🎯 Optionally add caching (Redis) for better performance

---

**Need help?** Check the platform-specific documentation:
- [Render Docs](https://render.com/docs)
- [Railway Docs](https://docs.railway.app)
- [Fly.io Docs](https://fly.io/docs)

