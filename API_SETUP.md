# API Setup Guide

This guide walks you through setting up all the APIs needed for the Travel Agent.

## Quick Checklist

- [ ] Amadeus API (Flights & Hotels)
- [ ] OpenWeatherMap API (Weather)
- [ ] Google Cloud APIs (Places & Maps)
- [ ] Groq API (LLM)
- [ ] Apify API (Airbnb)
- [ ] Eventbrite API (Events)

---

## 1. Amadeus API (Flights & Hotels)

**Purpose:** Real flight and hotel search data

**Steps:**
1. Go to https://developers.amadeus.com
2. Click "Create Account" or "Register"
3. Complete registration
4. Go to "My Self-Service" → "Create New App"
5. Select "Test" environment (instant approval)
6. Copy your **API Key** and **API Secret**

**Add to `.env`:**
```
AMADEUS_API_KEY=your_api_key_here
AMADEUS_API_SECRET=your_api_secret_here
AMADEUS_BASE_URL=https://test.api.amadeus.com
```

**Time:** ~5 minutes

**Notes:** Test environment works immediately but has limited routes. Perfect for MVP.

---

## 2. OpenWeatherMap API (Weather)

**Purpose:** Weather forecasts for destinations

**Steps:**
1. Go to https://openweathermap.org/api
2. Click "Sign Up" (top right)
3. Choose "Free" tier
4. Verify your email
5. Go to "API keys" tab
6. Copy your **API Key**

**Add to `.env`:**
```
OPENWEATHER_API_KEY=your_api_key_here
```

**Time:** ~2 minutes

**Free Tier:** 1,000 calls/day (plenty for testing)

---

## 3. Google Cloud APIs (Places & Maps)

**Purpose:** Activities, restaurants, and transportation

**Steps:**
1. Go to https://console.cloud.google.com
2. Sign in with Google account
3. Create a new project (or use existing)
4. Enable APIs:
   - Go to "APIs & Services" → "Library"
   - Search and enable "Places API"
   - Search and enable "Maps JavaScript API"
5. Create API Key:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "API Key"
   - Copy the key

**Add to `.env`:**
```
GOOGLE_PLACES_API_KEY=your_api_key_here
GOOGLE_MAPS_API_KEY=your_api_key_here
```

**Time:** ~5 minutes

**Free Tier:** $200/month credit (40,000+ requests typically)

---

## 4. Groq API (LLM - Itinerary Generation & Evaluation)

**Purpose:** AI to generate and evaluate travel itineraries

**Steps:**
1. Go to https://console.groq.com
2. Sign up with email or Google
3. Verify your email
4. Go to "API Keys" section
5. Click "Create API Key"
6. Copy your key

**Add to `.env`:**
```
GROQ_API_KEY=your_api_key_here
```

**Time:** ~2 minutes

**Free Tier:** 30 requests/minute, unlimited total (perfect for MVP)

---

## 5. Apify API (Airbnb via MCP)

**Purpose:** Real Airbnb listing data

**Steps:**
1. Go to https://apify.com
2. Sign up for free account
3. Go to "Settings" → "Integrations"
4. Copy your **Personal API Token**

**Add to `.env`:**
```
APIFY_API_KEY=your_api_token_here
APIFY_ACTOR_ID=apify~airbnb-scraper
```

**Time:** ~3 minutes

**Free Tier:** Limited credits, enough for testing

---

## 6. Eventbrite API (Events/Concerts)

**Purpose:** Find events and concerts at destinations

**Steps:**
1. Go to https://www.eventbrite.com
2. Sign up or log in
3. Go to Account Settings
4. Navigate to "Developer Links" or "API"
5. Register your application
6. Get your **Personal OAuth Token**

**Add to `.env`:**
```
EVENTBRITE_TOKEN=your_oauth_token_here
```

**Time:** ~3 minutes

**Free Tier:** Public API access available

---

## Complete Setup

After getting all API keys:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` and replace all placeholder values with your actual API keys

3. Restart n8n:
   ```bash
   docker-compose restart
   ```

---

## Testing Your API Keys

Once added to `.env`, you can test each API in n8n:

1. Start n8n: `docker-compose up -d`
2. Open http://localhost:5678
3. Create a test workflow
4. Add HTTP Request node for each API
5. Test connections individually

---

## Troubleshooting

**API not working?**
- Check that you copied the key correctly (no extra spaces)
- Verify the API is enabled (for Google Cloud)
- Check API quotas/limits haven't been exceeded
- Review API documentation for endpoint requirements

**Need help?**
- Check each API's official documentation
- Review n8n HTTP Request node examples
- See `WORKFLOW_GUIDE.md` for integration examples

---

## Total Setup Time

All APIs together: ~20-30 minutes

Most time is spent waiting for email verifications. Actual setup is quick!





