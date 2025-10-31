# 🔷 Vercel Deployment Guide

## ⚠️ Important Notes First

**Vercel CAN work for this API, but it's not the ideal choice:**

### Pros ✅
- Free tier available
- Easy GitHub integration
- Fast global CDN
- Automatic HTTPS

### Cons ⚠️
- **10-second timeout** on free tier (your API takes 2-5 seconds, so tight!)
- **Cold starts** can be slow (serverless architecture)
- **Better alternatives exist** (Render, Railway, Fly.io are better suited for Flask APIs)
- Requires specific file structure for Python

### Verdict
**It will work**, but **Render.com or Railway.app are better choices** for this Flask API.

---

## 🚀 How to Deploy on Vercel (If You Choose To)

### Prerequisites
- GitHub account
- Vercel account (free)
- Code pushed to GitHub

### Step 1: Push to GitHub

```bash
cd /Users/austinwarren/Downloads/geocode
git add .
git commit -m "Add Vercel configuration"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

### Step 2: Deploy on Vercel

1. **Go to [vercel.com](https://vercel.com)** and sign up
2. Click **"Add New..."** → **"Project"**
3. **Import Git Repository** → Select your repo
4. **Configure Project:**
   - Framework Preset: **Other**
   - Root Directory: `./`
   - Build Command: *Leave empty*
   - Output Directory: *Leave empty*
   - Install Command: `pip install -r requirements.txt`

5. Click **"Deploy"**

### Step 3: Wait for Deployment (2-3 minutes)

### Step 4: Your API is Live!

```
https://YOUR-PROJECT-NAME.vercel.app/api/demographics?lat=28.5383&lon=-81.5317&radius=3
```

---

## 🧪 Testing Your Vercel Deployment

**Health Check:**
```
https://YOUR-PROJECT.vercel.app/api/health
```

**API Root:**
```
https://YOUR-PROJECT.vercel.app/api
```

**Demographics Query:**
```
https://YOUR-PROJECT.vercel.app/api/demographics?lat=28.5383&lon=-81.5317&radius=3
```

---

## 📊 Vercel vs Better Alternatives

| Feature | Vercel | Render | Railway |
|---------|--------|--------|---------|
| **Timeout** | 10s (free) | None | None |
| **Cold Start** | ~3-5s | ~30s | ~5s |
| **Best For** | Frontend | APIs | APIs |
| **Flask Support** | Adapted | Native | Native |
| **Cost** | Free | Free | Free |
| **Recommendation** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🔧 Using Vercel API in Retool

If you deployed to Vercel:

**Base URL:**
```
https://YOUR-PROJECT.vercel.app
```

**Endpoint:**
```
/api/demographics
```

**Query Parameters:**
```javascript
{
  "lat": {{ yourLatVariable }},
  "lon": {{ yourLonVariable }},
  "radius": 3
}
```

---

## ⚠️ Limitations on Vercel

1. **10-second timeout** on Hobby (free) tier
   - Your API usually takes 2-5 seconds
   - Should be fine, but close to the limit
   - Census API delays could cause timeouts

2. **Cold starts**
   - First request after inactivity: 3-5 seconds
   - Subsequent requests: 2-3 seconds
   - Can feel slow for users

3. **Serverless architecture**
   - Not ideal for APIs that make external HTTP calls
   - Better suited for quick computations

---

## 💡 My Recommendation

**Use Render.com or Railway.app instead!**

Here's why:
- ✅ No timeout limits
- ✅ Native Flask support (no code adaptation needed)
- ✅ Better for APIs that call external services
- ✅ Just as easy to deploy
- ✅ More reliable for your use case

**See DEPLOYMENT.md** for the recommended deployment options.

---

## 🐛 Troubleshooting Vercel

### Error: "FUNCTION_INVOCATION_TIMEOUT"
- **Cause**: Request took longer than 10 seconds
- **Solution**: This is rare for your API, but if it happens:
  1. Try reducing the radius
  2. Consider upgrading to Pro ($20/mo for 60s timeout)
  3. **Better**: Switch to Render/Railway (no timeout)

### Error: "MODULE_NOT_FOUND"
- **Cause**: Missing dependencies
- **Solution**: Make sure `requirements.txt` is in root directory

### Cold starts are too slow
- **Cause**: Serverless architecture
- **Solution**: Vercel Pro has faster cold starts, or switch to Render/Railway

---

## 📝 Files Created for Vercel

✅ `vercel.json` - Vercel configuration
✅ `api/index.py` - Vercel-compatible API endpoint

These files are already in your project and ready to use!

---

## 🎯 Final Recommendation

**For Your Use Case (Retool + Demographics API):**

1. **Best Choice**: Render.com or Railway.app
   - No timeouts
   - Easier setup
   - More reliable

2. **Acceptable**: Vercel
   - Will work
   - Might have occasional timeouts
   - Requires specific structure

3. **Premium**: Fly.io
   - Fastest performance
   - No limitations

**See DEPLOYMENT.md for the recommended deployment guide!**

