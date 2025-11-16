# Deployment Guide

This guide will help you deploy the Travel Agent to Railway, Fly.io, or Render.

## 🚀 Quick Deploy Options

### Option 1: Railway (Easiest - Recommended)

1. **Sign up** at [railway.app](https://railway.app)
2. **Create a new project** → "Deploy from GitHub repo"
3. **Connect your GitHub repository**
4. **Add Environment Variables** in Railway dashboard:
   ```
   GROQ_API_KEY=your_groq_key
   AMADEUS_API_KEY=your_amadeus_key
   AMADEUS_API_SECRET=your_amadeus_secret
   OPENWEATHER_API_KEY=your_openweather_key
   GOOGLE_PLACES_API_KEY=your_google_places_key
   GOOGLE_MAPS_API_KEY=your_google_maps_key
   PORT=5000
   ```
5. **Deploy!** Railway will automatically detect the Dockerfile and deploy

**Railway will give you a URL like:** `https://your-app.railway.app`

---

### Option 2: Fly.io

1. **Install Fly CLI:**
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. **Login:**
   ```bash
   fly auth login
   ```

3. **Create app:**
   ```bash
   fly launch
   ```

4. **Set environment variables:**
   ```bash
   fly secrets set GROQ_API_KEY=your_key
   fly secrets set AMADEUS_API_KEY=your_key
   fly secrets set AMADEUS_API_SECRET=your_secret
   fly secrets set OPENWEATHER_API_KEY=your_key
   fly secrets set GOOGLE_PLACES_API_KEY=your_key
   fly secrets set GOOGLE_MAPS_API_KEY=your_key
   ```

5. **Deploy:**
   ```bash
   fly deploy
   ```

---

### Option 3: Render

1. **Sign up** at [render.com](https://render.com)
2. **Create a new Web Service**
3. **Connect your GitHub repository**
4. **Configure:**
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn --bind 0.0.0.0:$PORT app:app`
   - **Environment:** Python 3
5. **Add Environment Variables** in Render dashboard (same as Railway)
6. **Deploy!**

---

## 🔒 Privacy & Data

**Important:** This application is designed to be completely stateless:
- ✅ No database
- ✅ No data persistence
- ✅ No user tracking
- ✅ All requests are independent
- ✅ Data is only processed in memory and discarded after response

---

## 🧪 Testing Locally

Before deploying, test locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (or use .env file)
export GROQ_API_KEY=your_key
export AMADEUS_API_KEY=your_key
# ... etc

# Run the app
python app.py

# Visit http://localhost:5000
```

---

## 📝 Environment Variables

All API keys should be set as environment variables:

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API key for LLM | Yes |
| `AMADEUS_API_KEY` | Amadeus API key | Yes |
| `AMADEUS_API_SECRET` | Amadeus API secret | Yes |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key | Yes |
| `GOOGLE_PLACES_API_KEY` | Google Places API key | Yes |
| `GOOGLE_MAPS_API_KEY` | Google Maps API key | Yes |
| `PORT` | Server port (default: 5000) | No |

---

## 🐳 Docker Deployment

You can also deploy using Docker:

```bash
# Build image
docker build -t travel-agent .

# Run container
docker run -p 5000:5000 \
  -e GROQ_API_KEY=your_key \
  -e AMADEUS_API_KEY=your_key \
  -e AMADEUS_API_SECRET=your_secret \
  -e OPENWEATHER_API_KEY=your_key \
  -e GOOGLE_PLACES_API_KEY=your_key \
  -e GOOGLE_MAPS_API_KEY=your_key \
  travel-agent
```

---

## 🔧 Troubleshooting

**Port issues:**
- Make sure your platform sets the `PORT` environment variable
- The app will use port 5000 by default if `PORT` is not set

**API errors:**
- Check that all environment variables are set correctly
- Verify API keys are valid and have proper permissions

**CORS errors:**
- CORS is enabled for all origins by default
- If you need to restrict, modify `app.py` CORS settings

---

## 📊 Monitoring

After deployment, you can monitor:
- **Health endpoint:** `https://your-app.com/health`
- **Logs:** Check your platform's logs dashboard

---

## 🎉 Success!

Once deployed, share your URL with users to test. Remember:
- No data is saved
- Each request is independent
- Users can plan trips anonymously




