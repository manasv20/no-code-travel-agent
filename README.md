# AI-Powered Travel Planning Agent

A no-code AI-powered travel planning agent built with n8n, Ollama/Groq, and real-time travel APIs. This system generates personalized travel itineraries by combining real flight data, hotel options, weather forecasts, activities, and AI-generated recommendations.

## 🎯 Features

- **Personalized Itinerary Generation**: AI-powered travel planning based on user preferences
- **Real-Time Data Integration**: Live data from flights, hotels, weather, activities, and events
- **No-Code Workflow**: Built entirely with n8n visual workflows
- **AI Quality Evaluation**: Automatic quality checking of generated itineraries
- **Workshop-Friendly**: Designed to be taught and replicated easily

## 🏗️ Architecture

- **n8n**: Workflow orchestration (visual, no-code)
- **Ollama/Groq**: AI/LLM for itinerary generation and evaluation
- **Amadeus API**: Flight and hotel data
- **OpenWeatherMap**: Weather forecasts
- **Google Places/Maps**: Activities and transportation
- **Apify (Airbnb MCP)**: Vacation rental listings
- **Eventbrite**: Events and concerts

## 📋 Prerequisites

- Docker and Docker Compose installed
- Ollama installed locally (optional - can use Groq API instead)
- API keys for external services (see `API_SETUP.md`)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# See API_SETUP.md for detailed instructions
```

### 2. Get API Keys

Follow the step-by-step guide in `API_SETUP.md` to get all required API keys:
- Amadeus (Flights & Hotels)
- OpenWeatherMap (Weather)
- Google Cloud (Places & Maps)
- Groq (AI/LLM)
- Apify (Airbnb)
- Eventbrite (Events)

### 3. Start n8n

```bash
# Using Docker Compose (Recommended)
docker-compose up -d

# Or using the start script
chmod +x start-n8n.sh
./start-n8n.sh
```

### 4. Access n8n

Open your browser and go to: **http://localhost:5678**

Log in with credentials from your `.env` file.

### 5. Build Workflow

See `WORKFLOW_GUIDE.md` for detailed instructions on building the travel agent workflow in n8n.

## 📁 Project Structure

```
Travel Agent/
├── docker-compose.yml                    # Docker configuration
├── .env.example                          # Environment variables template
├── .env                                  # Your actual API keys (not in git)
├── API_SETUP.md                          # Step-by-step API signup guide
├── WORKFLOW_GUIDE.md                     # n8n workflow building guide
├── GEMINI_DEBATE_GUIDE.md                # Gemini Debate workflow guide
├── README.md                             # This file
├── travel-agent-n8n-workflow.json        # Main travel agent workflow
├── Gemini Debate (Amadeus + SerpAPI).json # Multi-agent debate workflow
├── start-n8n.sh                         # Start script
└── stop-n8n.sh                          # Stop script
```

## 🔧 Configuration

### Environment Variables

All configuration is done via the `.env` file. Copy `.env.example` to `.env` and fill in your values.

**Required for Main Travel Agent:**
- `N8N_BASIC_AUTH_USER`: Username for n8n access
- `N8N_BASIC_AUTH_PASSWORD`: Password for n8n access
- `GROQ_API_KEY`: For AI itinerary generation
- `AMADEUS_API_KEY` & `AMADEUS_API_SECRET`: For flight/hotel data
- `OPENWEATHER_API_KEY`: For weather data
- `GOOGLE_PLACES_API_KEY`: For activities
- `APIFY_API_KEY`: For Airbnb listings
- `EVENTBRITE_TOKEN`: For events

**Additional for Gemini Debate Workflow:**
- `GOOGLE_GEMINI_API_KEY`: For Gemini Pro/Flash models
- `OPENAI_API_KEY`: For Intake Specialist agent
- `SERPAPI_KEY`: For activity/restaurant search

See `.env.example` for all available options.

## 📦 Available Workflows

This repository contains multiple n8n workflows for different travel planning approaches:

### 1. Travel Agent (Chat-Based)
- **File**: `travel-agent-n8n-workflow.json`
- **Description**: Main travel planning workflow with LLM extraction, real-time API integration, and itinerary generation
- **Features**: Natural language processing, multi-API integration, error handling
- **See**: Main workflow documentation above

### 2. Gemini Debate (Amadeus + SerpAPI)
- **File**: `Gemini Debate (Amadeus + SerpAPI).json`
- **Description**: Multi-agent debate system that creates balanced itineraries through agent collaboration
- **Features**: 
  - Three specialized AI agents (Snob, Miser, Boss)
  - Real-time flight pricing via Amadeus
  - Activity/restaurant search via SerpAPI
  - Intelligent synthesis of luxury vs budget options
- **See**: `GEMINI_DEBATE_GUIDE.md` for complete setup and usage instructions

## 📚 Documentation

- **`API_SETUP.md`**: Complete guide to getting all API keys
- **`WORKFLOW_GUIDE.md`**: How to build workflows in n8n
- **`GEMINI_DEBATE_GUIDE.md`**: Complete guide for the Gemini Debate workflow
- **`DEPLOYMENT.md`**: Cloud deployment instructions (coming soon)

## 🧪 Testing

1. Start n8n locally
2. Build workflow in n8n (see `WORKFLOW_GUIDE.md`)
3. Test with sample inputs:
   - Destination: Paris
   - Dates: 7 days
   - Budget: $2000
   - Preferences: Museums, food

## 🚢 Deployment

For cloud deployment, see `DEPLOYMENT.md` (coming soon).

Recommended platforms:
- Railway (easiest)
- Fly.io
- Render

## 🤝 Contributing

This project is designed to be workshop-friendly. All workflows are built visually in n8n and can be exported/shared.

## 📝 License

MIT

## 🙏 Acknowledgments

Built with:
- [n8n](https://n8n.io) - Workflow automation
- [Ollama](https://ollama.com) - Local LLM
- [Groq](https://groq.com) - Fast LLM API
- Various travel APIs (see `API_SETUP.md`)

## 📞 Support

For setup help, see `API_SETUP.md` and `WORKFLOW_GUIDE.md`.
