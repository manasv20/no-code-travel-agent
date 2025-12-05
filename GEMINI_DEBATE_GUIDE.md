# Gemini Debate Workflow Guide

## Overview

The **Gemini Debate (Amadeus + SerpAPI)** workflow is an advanced multi-agent travel planning system that uses a "debate" approach to create balanced, value-optimized travel itineraries. Instead of a single AI making decisions, three specialized agents collaborate:

1. **The Snob** - Creates a luxury, high-end itinerary
2. **The Miser** - Creates a budget-friendly alternative and critiques the Snob
3. **The Boss** - Synthesizes both proposals into a balanced, value-optimized final itinerary

This approach ensures you get the best of both worlds: luxury where it matters (experiences, food) and savings where it doesn't.

## 🎯 Key Features

- **Multi-Agent Architecture**: Three specialized AI agents with distinct personalities and goals
- **Real-Time Data**: Uses Amadeus API for flight prices and SerpAPI for activities, restaurants, and local insights
- **Intelligent Synthesis**: The Boss agent analyzes both proposals and creates a balanced itinerary
- **Conversational Interface**: Natural chat-based interaction to gather travel requirements
- **Memory Management**: Maintains conversation context across the planning process

## 🏗️ Architecture

### Agent Flow

```
User Chat
    ↓
Agent 0: The Intake Specialist (OpenAI)
    ↓
Check: Is Info Complete?
    ↓ (if complete)
Get Amadeus Token
    ↓
Agent 1: The Snob (Gemini Pro)
    ↓
Agent 2: The Miser (Gemini Flash)
    ↓
Agent 3: The Boss (Gemini Pro)
    ↓
Final Balanced Itinerary
```

### Agents Explained

#### Agent 0: The Intake Specialist
- **Model**: OpenAI GPT
- **Role**: Gathers all required travel information
- **Required Data**:
  1. Origin City
  2. Destination
  3. Dates/Duration
  4. Number of Travelers
  5. Age Group
  6. Occasion (Birthday, Anniversary, etc.)
  7. Vibe (Relaxed, Party, Adventure, Foodie, Artsy)
  8. Budget (Low, Medium, High)
- **Output**: Returns `##READY##` when all information is collected

#### Agent 1: The Snob
- **Model**: Gemini Pro 2.5
- **Role**: Creates a realistic luxury itinerary
- **Tools**:
  - Amadeus Flight Search (Business Class flights)
  - SerpAPI - Activities (luxury experiences)
  - SerpAPI - Restaurants (fine dining, Michelin stars)
  - SerpAPI - Vibe (premium neighborhoods, scenes)
- **Strategy**: Focuses on premium experiences, high-end hotels, fine dining, and VIP activities

#### Agent 2: The Miser
- **Model**: Gemini Flash (faster, cheaper)
- **Role**: Creates budget alternatives and critiques the Snob's expensive choices
- **Tools**:
  - Amadeus Flight Search (Economy flights)
  - SerpAPI - Activities (free/cheap activities)
  - SerpAPI - Restaurants (budget eats)
  - SerpAPI - Vibe (affordable neighborhoods)
- **Strategy**: Finds cost-effective alternatives and highlights where the Snob overspends

#### Agent 3: The Boss
- **Model**: Gemini Pro 2.5
- **Role**: Synthesizes both proposals into a balanced itinerary
- **Input**: Receives both The Snob's and The Miser's proposals
- **Output**: A detailed markdown itinerary with:
  - Decision matrix comparing all options
  - Final balanced choices
  - Day-by-day master itinerary
  - Total estimated cost

## 📋 Prerequisites

### Required API Keys

1. **Google Gemini API** (for Snob, Miser, and Boss agents)
   - Get from: [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Models used: `gemini-2.5-pro`, `gemini-pro-latest`

2. **OpenAI API** (for Intake Specialist)
   - Get from: [OpenAI Platform](https://platform.openai.com/api-keys)
   - Any GPT model works

3. **Amadeus API** (for flight search)
   - Get from: [Amadeus for Developers](https://developers.amadeus.com/)
   - Required: API Key and API Secret
   - Base URL: `https://test.api.amadeus.com` (test) or `https://api.amadeus.com` (production)

4. **SerpAPI** (for activities, restaurants, and local search)
   - Get from: [SerpAPI](https://serpapi.com/)
   - Used for: Google search results for activities, restaurants, and local insights

### n8n Setup

1. **Install n8n** (if not already installed)
   ```bash
   docker-compose up -d
   ```

2. **Access n8n**: http://localhost:5678

3. **Install Required n8n Nodes**:
   - `@n8n/n8n-nodes-langchain` (for AI agents)
   - Standard HTTP Request nodes (for API calls)

## 🚀 Setup Instructions

### Step 1: Import the Workflow

1. Open n8n at http://localhost:5678
2. Click **"Workflows"** → **"Import from File"**
3. Select `Gemini Debate (Amadeus + SerpAPI).json`
4. The workflow will be imported with all nodes

### Step 2: Configure Credentials

#### Google Gemini API
1. In n8n, go to **Credentials** → **Add Credential**
2. Select **"Google Gemini (PaLM) API"**
3. Enter your API key
4. Name it (e.g., "Google Gemini API")
5. Update all three Gemini nodes to use this credential:
   - Gemini Pro (Boss)
   - Gemini Pro (Snob)
   - Gemini Flash (Miser)

#### OpenAI API
1. Go to **Credentials** → **Add Credential**
2. Select **"OpenAI API"**
3. Enter your API key
4. Update "OpenAI Chat Model" node to use this credential

#### Amadeus API
1. Set environment variables in your `.env` file:
   ```env
   AMADEUS_API_KEY=your_key_here
   AMADEUS_API_SECRET=your_secret_here
   AMADEUS_BASE_URL=https://test.api.amadeus.com
   ```

#### SerpAPI
1. Go to **Credentials** → **Add Credential**
2. Select **"SerpAPI"**
3. Enter your API key
4. Update both SerpAPI tool nodes to use this credential

### Step 3: Create Missing Tool Nodes

The workflow references these custom tool nodes that need to be created:

#### Amadeus Flight Search Tool
1. Create a new **Code** node
2. Name it: **"Amadeus Flight Search"**
3. This should be a LangChain tool that:
   - Accepts: origin (IATA code), destination (IATA code), date (YYYY-MM-DD)
   - Calls Amadeus Flight Offers API
   - Returns: Flight options with prices

#### SerpAPI Tool Nodes
Create three separate SerpAPI tool nodes:
1. **SerpAPI - Activities**: Searches for activities/attractions
2. **SerpAPI - Restaurants**: Searches for restaurants
3. **SerpAPI - Vibe**: Searches for neighborhoods/local scenes

Each should use the SerpAPI credential and be configured as LangChain tools.

**Note**: The workflow currently references these as tools, but you may need to create wrapper Code nodes that use the SerpAPI HTTP Request node internally.

### Step 4: Activate the Workflow

1. Open the workflow in n8n
2. Click **"Active"** toggle to activate
3. The workflow will now listen for chat messages

## 💬 Usage

### Starting a Conversation

1. The workflow starts with **"User Chat"** trigger
2. Begin chatting with the Intake Specialist
3. Answer questions about your trip:
   - Where are you flying from?
   - Where do you want to go?
   - When are you traveling?
   - How many travelers?
   - What's your age group?
   - What's the occasion?
   - What vibe are you looking for?
   - What's your budget?

### Example Conversation

```
User: I want to plan a trip to Paris
Agent 0: Great! I'd love to help you plan your trip to Paris. 
        Where are you flying from?
User: New York
Agent 0: Perfect! When are you planning to travel?
User: Next month, for 5 days
Agent 0: How many people will be traveling?
...
[Continues until all 8 data points are collected]
Agent 0: ##READY## 
        Summary: 2 travelers, Paris, 5 days, Foodie vibe, High budget
```

### After Information is Complete

Once the Intake Specialist outputs `##READY##`:

1. **Get Amadeus Token**: Retrieves authentication token
2. **Agent 1 (The Snob)**: Creates luxury itinerary
   - Searches for Business Class flights
   - Finds luxury hotels
   - Recommends Michelin-starred restaurants
   - Suggests VIP experiences
3. **Agent 2 (The Miser)**: Creates budget alternative
   - Searches for Economy flights
   - Finds budget accommodations
   - Recommends affordable eats
   - Suggests free/cheap activities
4. **Agent 3 (The Boss)**: Synthesizes both
   - Creates decision matrix
   - Picks best value options
   - Generates final balanced itinerary

### Output Format

The Boss outputs a structured markdown itinerary:

```markdown
## ✈️ The Verdict
[Strategy explanation]

### ⚖️ The Decision Matrix
| Category | Snob's Suggestion | Miser's Suggestion | The Boss's Choice | Cost |
| :--- | :--- | :--- | :--- | :--- |
| **Flights** | Business Class | Economy | Premium Economy | $1,200 |
| **Accommodation** | 5-Star Hotel | Hostel | Boutique Hotel | $150/night |
| **Dining** | Michelin Stars | Street Food | Mix of Both | $80/day |
| **Activities** | VIP Tours | Free Walking | Guided Tours | $50/day |

### 🗓️ The Master Itinerary
**Day 1**
* 🕒 **Morning:** [Activity]
* 🍽️ **Lunch:** [Restaurant]
* 🕒 **Afternoon:** [Activity]
* 🍷 **Dinner:** [Restaurant]

---

### 💰 Total Estimated Trip Cost: $2,500
```

## 🔧 Customization

### Adjusting Agent Personalities

Edit the system messages in each agent node:

- **The Snob**: Make it more/less luxury-focused
- **The Miser**: Adjust budget sensitivity
- **The Boss**: Change synthesis strategy

### Adding More Tools

You can add more tools to agents:
- Hotel search APIs
- Weather APIs
- Event/concert APIs
- Transportation APIs

### Changing Models

- **Intake Specialist**: Can use any OpenAI model
- **The Snob**: Uses Gemini Pro (can switch to other models)
- **The Miser**: Uses Gemini Flash (faster, cheaper)
- **The Boss**: Uses Gemini Pro (can switch to other models)

## 🐛 Troubleshooting

### "Tool not found" Errors
- Ensure all tool nodes are created and properly connected
- Check that tool nodes are configured as LangChain tools

### API Rate Limits
- Amadeus test API has rate limits
- SerpAPI free tier has limited requests
- Consider adding delays or caching

### Memory Issues
- Window Buffer Memory stores conversation history
- Adjust buffer size if needed
- Clear memory between sessions if needed

### Missing Information
- The Intake Specialist will keep asking until all 8 data points are collected
- If stuck, check the "Check: Is Info Complete?" node logic

## 📚 Related Documentation

- [n8n LangChain Documentation](https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.agent/)
- [Amadeus API Documentation](https://developers.amadeus.com/)
- [SerpAPI Documentation](https://serpapi.com/)
- [Google Gemini API Documentation](https://ai.google.dev/docs)

## 🤝 Contributing

This workflow is designed to be extended. Consider:
- Adding more specialized agents
- Integrating more data sources
- Improving the synthesis logic
- Adding cost tracking and comparison features

## 📝 License

MIT


