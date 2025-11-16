"""
Travel Agent - All Agent Functions
Extracted from notebook for use in API
"""
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any
import os

# API Keys from environment variables
# LLM Provider: Use Groq (fast) or Ollama (local)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq")  # "groq" or "ollama"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")  # Fast model
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY", "15cHKYLNR0Qaetnd8rmcinQ1t8mA6m15")
AMADEUS_API_SECRET = os.getenv("AMADEUS_API_SECRET", "SA3PA8GuYDWYuDlI")
AMADEUS_BASE_URL = os.getenv("AMADEUS_BASE_URL", "https://test.api.amadeus.com")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "7bcf72ef912df41a24622644a1363e21")
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "AIzaSyCZdqUvrFfGv6d0uzXDXRisPnp4zj433B4")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "AIzaSyCZdqUvrFfGv6d0uzXDXRisPnp4zj433B4")
APIFY_API_KEY = os.getenv("APIFY_API_KEY", "")
APIFY_ACTOR_ID = os.getenv("APIFY_ACTOR_ID", "apify~airbnb-scraper")
EVENTBRITE_TOKEN = os.getenv("EVENTBRITE_TOKEN", "")

def get_city_code(city_name: str, access_token: str = None) -> str:
    """Convert city name to IATA airport code - will be replaced after call_llm is defined"""
    # Temporary stub - will be replaced after call_llm is available
    if not city_name:
        return "NYC"
    return city_name.upper()[:3] if len(city_name) >= 3 else "NYC"

def get_amadeus_token() -> Dict[str, str]:
    """Get Amadeus API access token"""
    url = f"{AMADEUS_BASE_URL}/v1/security/oauth2/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "grant_type": "client_credentials",
        "client_id": AMADEUS_API_KEY,
        "client_secret": AMADEUS_API_SECRET
    }
    response = requests.post(url, headers=headers, data=data)
    response.raise_for_status()
    token_data = response.json()
    return {
        "access_token": token_data["access_token"],
        "token_type": token_data.get("token_type", "Bearer")
    }

def weather_agent(destination: str, start_date: str, end_date: str) -> Dict[str, Any]:
    """Get weather forecast for destination"""
    try:
        current_url = "https://api.openweathermap.org/data/2.5/weather"
        current_params = {"q": destination, "appid": OPENWEATHER_API_KEY, "units": "metric"}
        current_response = requests.get(current_url, params=current_params)
        current_response.raise_for_status()
        current_weather = current_response.json()
        
        forecast_url = "https://api.openweathermap.org/data/2.5/forecast"
        forecast_params = {"q": destination, "appid": OPENWEATHER_API_KEY, "units": "metric"}
        forecast_response = requests.get(forecast_url, params=forecast_params)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()
        
        return {"status": "success", "current": current_weather, "forecast": forecast_data}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def activities_agent(destination: str, preferences: str = "", age_group: str = "") -> Dict[str, Any]:
    """Get activities, attractions, and restaurants using Google Places API (New)"""
    try:
        url = "https://places.googleapis.com/v1/places:searchText"
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": GOOGLE_PLACES_API_KEY,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.priceLevel,places.types,places.location"
        }
        query = f"things to do in {destination}"
        if preferences:
            query += f" {preferences}"
        payload = {"textQuery": query}
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        places_data = response.json()
        
        restaurant_query = f"restaurants in {destination}"
        restaurant_payload = {"textQuery": restaurant_query}
        restaurant_response = requests.post(url, headers=headers, json=restaurant_payload)
        restaurant_data = restaurant_response.json() if restaurant_response.status_code == 200 else {}
        
        return {
            "status": "success",
            "attractions": places_data.get("places", []),
            "restaurants": restaurant_data.get("places", [])
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

def hotel_agent(destination: str, check_in: str, check_out: str, adults: int, access_token: str) -> Dict[str, Any]:
    """Search for hotels and get offers"""
    try:
        city_code = get_city_code(destination, access_token)
        search_url = f"{AMADEUS_BASE_URL}/v1/reference-data/locations/hotels/by-city"
        search_headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
        search_params = {"cityCode": city_code}
        search_response = requests.get(search_url, headers=search_headers, params=search_params)
        search_response.raise_for_status()
        hotels_data = search_response.json()
        
        hotel_ids = [hotel["hotelId"] for hotel in hotels_data.get("data", [])[:5]]
        if not hotel_ids:
            return {"status": "error", "message": "No hotels found"}
        
        offers_url = f"{AMADEUS_BASE_URL}/v3/shopping/hotel-offers"
        offers_headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
        offers_params = {
            "hotelIds": ",".join(hotel_ids),
            "adults": adults,
            "checkInDate": check_in,
            "checkOutDate": check_out
        }
        offers_response = requests.get(offers_url, headers=offers_headers, params=offers_params)
        offers_response.raise_for_status()
        offers_data = offers_response.json()
        
        return {"status": "success", "hotels": offers_data.get("data", [])}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def flight_agent(origin: str, destination: str, departure_date: str, adults: int, access_token: str) -> Dict[str, Any]:
    """Get flight offers"""
    try:
        origin_code = get_city_code(origin, access_token) if origin else "NYC"
        dest_code = get_city_code(destination, access_token)
        url = f"{AMADEUS_BASE_URL}/v2/shopping/flight-offers"
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
        params = {
            "originLocationCode": origin_code,
            "destinationLocationCode": dest_code,
            "departureDate": departure_date,
            "adults": adults,
            "max": 5
        }
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return {"status": "success", "flights": response.json().get("data", [])}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def transportation_agent(destination: str, origin: str = "") -> Dict[str, Any]:
    """Get transportation options using Google Maps API"""
    try:
        if origin:
            directions_url = "https://maps.googleapis.com/maps/api/directions/json"
            directions_params = {
                "origin": origin,
                "destination": destination,
                "key": GOOGLE_MAPS_API_KEY,
                "alternatives": "true"
            }
            directions_response = requests.get(directions_url, params=directions_params)
            directions_data = directions_response.json() if directions_response.status_code == 200 else {}
        else:
            directions_data = {}
        
        transit_info = {
            "message": "Public transit information available via Google Maps",
            "destination": destination
        }
        return {"status": "success", "directions": directions_data, "transit_info": transit_info}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def airbnb_agent(destination: str, check_in: str, check_out: str, adults: int) -> Dict[str, Any]:
    """Get vacation rental suggestions - tries Apify if available, otherwise provides free alternatives"""
    
    # Try Apify API if configured (has free tier with limited credits)
    if APIFY_API_KEY and APIFY_API_KEY != "your_apify_api_key":
        try:
            url = f"https://api.apify.com/v2/acts/{APIFY_ACTOR_ID}/runs"
            headers = {
                "Authorization": f"Bearer {APIFY_API_KEY}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "locationQuery": destination,
                "checkIn": check_in,
                "checkOut": check_out,
                "adults": adults,
                "maxResults": 10
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            
            if response.status_code == 201:
                run_data = response.json()
                run_id = run_data["data"]["id"]
                return {
                    "status": "success",
                    "message": "Airbnb search initiated via Apify",
                    "run_id": run_id,
                    "note": "Results available via Apify API polling"
                }
        except Exception as e:
            pass  # Fall through to free alternative
    
    # FREE ALTERNATIVE: Use Google Places to find vacation rentals, apartments, guesthouses
    # This is completely free and works with existing Google Places API
    try:
        url = "https://places.googleapis.com/v1/places:searchText"
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": GOOGLE_PLACES_API_KEY,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.rating,places.priceLevel"
        }
        
        # Search for vacation rental alternatives
        rental_queries = [
            f"vacation rentals in {destination}",
            f"apartments for rent in {destination}",
            f"guesthouses in {destination}",
            f"bed and breakfast in {destination}"
        ]
        
        rentals_list = []
        for query in rental_queries[:2]:  # Limit to 2 queries to save API calls
            payload = {"textQuery": query}
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                places_data = response.json()
                places = places_data.get("places", [])
                for place in places[:3]:  # Limit to 3 per query
                    name = place.get("displayName", {}).get("text", "Unknown")
                    address = place.get("formattedAddress", "")
                    rating = place.get("rating", 0)
                    rentals_list.append({
                        "name": name,
                        "address": address,
                        "rating": rating,
                        "type": "vacation_rental_alternative",
                        "source": "google_places",
                        "note": "Check availability and pricing directly with the property"
                    })
        
        if rentals_list:
            return {
                "status": "success",
                "rentals": rentals_list,
                "count": len(rentals_list),
                "note": "Free alternative: Vacation rental suggestions from Google Places. Check directly with properties for availability.",
                "source": "google_places_free"
            }
    except Exception as e:
        pass
    
    # If nothing found, return helpful message
    return {
        "status": "success",
        "rentals": [],
        "count": 0,
        "message": "No vacation rentals found via free sources",
        "suggestion": f"Try searching 'vacation rentals {destination}' on Airbnb, VRBO, or Booking.com directly",
        "source": "free_alternative"
    }

def events_agent(destination: str, start_date: str, end_date: str) -> Dict[str, Any]:
    """Get events and concerts - tries Eventbrite API first, falls back to free alternatives"""
    events_list = []
    
    # Try Eventbrite API if token is configured
    if EVENTBRITE_TOKEN and EVENTBRITE_TOKEN != "your_eventbrite_token":
        try:
            url = "https://www.eventbriteapi.com/v3/events/search/"
            headers = {
                "Authorization": f"Bearer {EVENTBRITE_TOKEN}",
                "Content-Type": "application/json"
            }
            
            start_datetime = f"{start_date}T00:00:00"
            end_datetime = f"{end_date}T23:59:59"
            
            params = {
                "q": destination,
                "location.address": destination,
                "start_date.range_start": start_datetime,
                "start_date.range_end": end_datetime,
                "expand": "venue",
                "status": "live",
                "order_by": "date",
                "page_size": 20
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            events_data = response.json()
            events_list.extend(events_data.get("events", []))
        except Exception as e:
            pass  # Fall through to free alternatives
    
    # FREE ALTERNATIVE: Use Google Places to find event venues and suggest checking them
    # This is completely free and works with existing Google Places API
    try:
        # Search for event venues, concert halls, theaters in the destination
        url = "https://places.googleapis.com/v1/places:searchText"
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": GOOGLE_PLACES_API_KEY,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.types"
        }
        
        # Search for event venues
        venue_queries = [
            f"concert halls in {destination}",
            f"theaters in {destination}",
            f"event venues in {destination}",
            f"music venues in {destination}"
        ]
        
        for query in venue_queries[:2]:  # Limit to 2 queries to save API calls
            payload = {"textQuery": query}
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            if response.status_code == 200:
                places_data = response.json()
                venues = places_data.get("places", [])
                # Convert venues to event-like format
                for venue in venues[:3]:  # Limit to 3 per query
                    venue_name = venue.get("displayName", {}).get("text", "Unknown Venue")
                    venue_address = venue.get("formattedAddress", "")
                    events_list.append({
                        "name": {"text": f"Check {venue_name} for events"},
                        "venue": {"name": venue_name, "address": {"localized_address_display": venue_address}},
                        "start": {"local": start_date},
                        "description": {"text": f"Visit {venue_name} - check their website for scheduled events during your trip"},
                        "url": "",
                        "free_source": "google_places"
                    })
    except Exception as e:
        pass
    
    # If we have any events, return them
    if events_list:
        return {
            "status": "success",
            "events": events_list,
            "count": len(events_list),
            "note": "Includes free venue suggestions from Google Places"
        }
    
    # If nothing found, return a helpful message
    return {
        "status": "success",
        "events": [],
        "count": 0,
        "message": "No events found. Try checking local event websites or venue calendars.",
        "suggestion": f"Search for 'events in {destination} {start_date}' on Google or check local venue websites"
    }

def aggregate_data(user_input: Dict[str, Any], weather_data: Dict, activities_data: Dict,
                   hotel_data: Dict, flight_data: Dict, transport_data: Dict,
                   airbnb_data: Dict = None, events_data: Dict = None) -> Dict[str, Any]:
    """Aggregate all collected data into a single structure"""
    result = {
        "user_input": user_input,
        "weather": weather_data,
        "activities": activities_data,
        "hotels": hotel_data,
        "flights": flight_data,
        "transportation": transport_data,
        "timestamp": datetime.now().isoformat()
    }
    
    # Add optional data if available
    if airbnb_data:
        result["airbnb"] = airbnb_data
    if events_data:
        result["events"] = events_data
    
    return result

def call_llm(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    """Call LLM API - supports Groq (fast) or Ollama (local)
    
    Args:
        prompt: User prompt
        system_prompt: System prompt (optional)
        json_mode: If True, forces JSON output format (Groq only)
    """
    if LLM_PROVIDER.lower() == "groq":
        return call_groq(prompt, system_prompt, json_mode=json_mode)
    else:
        # Ollama doesn't support JSON mode, but we can still request JSON in prompt
        if json_mode and system_prompt:
            system_prompt = system_prompt + " Return ONLY valid JSON, no other text."
        return call_ollama(prompt, system_prompt)

def call_groq(prompt: str, system_prompt: str = None, json_mode: bool = False) -> str:
    """Call Groq API - much faster than Ollama
    
    Args:
        prompt: User prompt
        system_prompt: System prompt (optional)
        json_mode: If True, forces JSON output format (guarantees valid JSON)
    """
    try:
        from groq import Groq
        from tenacity import retry, stop_after_attempt, wait_exponential
        
        if not GROQ_API_KEY:
            raise Exception("GROQ_API_KEY not set in environment variables")
        
        client = Groq(api_key=GROQ_API_KEY)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Prepare request parameters
        request_params = {
            "model": GROQ_MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000,
            "timeout": 30
        }
        
        # Add JSON mode if requested (guarantees valid JSON output)
        if json_mode:
            request_params["response_format"] = {"type": "json_object"}
            # Ensure system prompt mentions JSON requirement
            if system_prompt and "json" not in system_prompt.lower():
                messages[0]["content"] = system_prompt + " Return ONLY valid JSON, no other text."
        
        @retry(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=2, max=10),
            reraise=True
        )
        def _make_request():
            return client.chat.completions.create(**request_params)
        
        response = _make_request()
        return response.choices[0].message.content
        
    except ImportError:
        raise Exception("groq package not installed. Run: pip install groq")
    except Exception as e:
        raise Exception(f"Groq API error: {str(e)}")

def call_ollama(prompt: str, system_prompt: str = None) -> str:
    """Call Ollama API (fallback if Groq not available)"""
    url = f"{OLLAMA_HOST}/api/generate"
    
    # Format prompt with system prompt if provided
    full_prompt = prompt
    if system_prompt:
        full_prompt = f"{system_prompt}\n\nUser: {prompt}\nAssistant:"
    
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "num_predict": 1000
        }
    }
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        
        if "error" in result:
            error_msg = result.get("error", "Unknown error")
            raise Exception(f"Ollama error: {error_msg}")
        
        return result.get("response", "")
    except requests.exceptions.HTTPError as e:
        try:
            error_data = e.response.json()
            error_msg = error_data.get("error", str(e))
        except:
            error_msg = str(e)
        
        if e.response.status_code == 404:
            try:
                pull_url = f"{OLLAMA_HOST}/api/pull"
                pull_response = requests.post(pull_url, json={"name": OLLAMA_MODEL}, timeout=300)
                response = requests.post(url, json=payload, timeout=60)
                response.raise_for_status()
                result = response.json()
                if "error" in result:
                    raise Exception(f"Ollama error after pull: {result.get('error')}")
                return result.get("response", "")
            except Exception as pull_error:
                raise Exception(f"Ollama model pull failed: {str(pull_error)}")
        raise Exception(f"Ollama API error: {error_msg}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Ollama API connection error: {str(e)}")

# Now define get_city_code properly (after call_llm is defined)
def get_city_code_impl(city_name: str, access_token: str = None) -> str:
    """Convert city name to IATA airport code using LLM, with Amadeus API fallback"""
    if not city_name:
        return "NYC"  # Default fallback
    
    city_name = city_name.strip()
    
    # Try Amadeus Location API first (most reliable)
    if access_token:
        try:
            url = f"{AMADEUS_BASE_URL}/v1/reference-data/locations"
            headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
            params = {
                "subType": "AIRPORT,CITY",
                "keyword": city_name,
                "max": 1
            }
            response = requests.get(url, headers=headers, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                locations = data.get("data", [])
                if locations:
                    # Get the IATA code from the first result
                    iata_code = locations[0].get("iataCode")
                    if iata_code:
                        return iata_code
        except:
            pass  # Fall through to LLM
    
    # Use LLM to convert city name to IATA code
    try:
        prompt = f"""Convert this city name to its main airport IATA code (3 letters). Return ONLY the code, nothing else.

Examples:
- "New Orleans" → MSY
- "New York" → JFK
- "Los Angeles" → LAX
- "Paris" → CDG
- "London" → LHR
- "Tokyo" → NRT
- "Boston" → BOS
- "Chicago" → ORD

City: {city_name}
IATA code:"""
        
        code = call_llm(prompt, "You are a travel assistant. Return ONLY the 3-letter IATA airport code.")
        code = code.strip().upper()
        
        # Validate it looks like an IATA code (3 letters)
        if len(code) == 3 and code.isalpha():
            return code
    except:
        pass
    
    # Final fallback: use first 3 letters of city name (not ideal but works)
    return city_name.upper()[:3] if len(city_name) >= 3 else "NYC"

# Replace the stub with the real implementation (now that call_llm is available)
get_city_code = get_city_code_impl

def ai_generation_agent(aggregated_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate personalized itinerary using Ollama LLM"""
    try:
        user_input = aggregated_data["user_input"]
        
        # Simplify the data to avoid token limits
        weather_summary = ""
        if aggregated_data.get('weather', {}).get('status') == 'success':
            current = aggregated_data['weather'].get('current', {})
            if current:
                weather_summary = f"Current: {current.get('weather', [{}])[0].get('main', 'N/A')}, {current.get('main', {}).get('temp', 'N/A')}°C"
        
        # Extract specific activities and restaurants from API data
        attractions_list = []
        restaurants_list = []
        if aggregated_data.get('activities', {}).get('status') == 'success':
            attractions = aggregated_data['activities'].get('attractions', [])[:10]
            restaurants = aggregated_data['activities'].get('restaurants', [])[:10]
            attractions_list = [a.get('displayName', {}).get('text', '') for a in attractions if isinstance(a.get('displayName'), dict) and a.get('displayName', {}).get('text')]
            restaurants_list = [r.get('displayName', {}).get('text', '') for r in restaurants if isinstance(r.get('displayName'), dict) and r.get('displayName', {}).get('text')]
        
        # Extract hotel data
        hotels_list = []
        if aggregated_data.get('hotels', {}).get('status') == 'success':
            hotels = aggregated_data['hotels'].get('hotels', [])[:5]
            hotels_list = [h.get('name', '') for h in hotels if h.get('name')]
        
        # Calculate number of days
        from datetime import datetime
        try:
            start_date = datetime.strptime(user_input.get('startDate', ''), '%Y-%m-%d')
            end_date = datetime.strptime(user_input.get('endDate', ''), '%Y-%m-%d')
            num_days = (end_date - start_date).days + 1
        except:
            num_days = 3
        
        system_prompt = "You are an expert travel planner. Create detailed, unique, day-by-day itineraries with specific activities. Return ONLY valid JSON, no other text."
        
        destination = user_input.get('destination', 'N/A')
        
        # Build detailed prompt with specific instructions
        prompt = f"""Create a detailed {num_days}-day travel itinerary for {destination}.

DESTINATION: {destination}
DATES: {user_input.get('startDate', 'N/A')} to {user_input.get('endDate', 'N/A')} ({num_days} days)
BUDGET: ${user_input.get('budget', 'N/A')}
TRAVELERS: {user_input.get('travelers', 'N/A')}
AGE GROUP: {user_input.get('ageGroup', 'Adults')}
SPECIAL OCCASIONS: {user_input.get('specialOccasions', 'None')}
PREFERENCES: {user_input.get('preferences', 'None')}

WEATHER FORECAST: {weather_summary if weather_summary else 'Check local weather'}

AVAILABLE ATTRACTIONS IN {destination}:
{chr(10).join([f"- {attr}" for attr in attractions_list[:10]]) if attractions_list else "Use your knowledge of popular attractions in " + destination}

AVAILABLE RESTAURANTS IN {destination}:
{chr(10).join([f"- {rest}" for rest in restaurants_list[:10]]) if restaurants_list else "Use your knowledge of popular restaurants in " + destination}

AVAILABLE HOTELS:
{chr(10).join([f"- {hotel}" for hotel in hotels_list[:5]]) if hotels_list else "Suggest hotels in " + destination}

CRITICAL REQUIREMENTS:
1. Create UNIQUE activities for EACH day - do NOT repeat the same activities
2. Use SPECIFIC names of attractions, restaurants, and places (not generic descriptions)
3. Each day should have a different theme or focus (e.g., Day 1: Historic sites, Day 2: Food tour, Day 3: Museums, Day 4: Local neighborhoods)
4. Include 3-5 specific activities per day
5. Include 2-3 specific restaurant recommendations per day
6. Activities should be realistic and achievable in one day
7. Consider the weather when suggesting activities
8. Budget-conscious suggestions if budget is specified
9. All locations must be in {destination} - be specific with neighborhood names

Return ONLY JSON (no markdown, no explanations). Create exactly {num_days} days in the itinerary array, each with UNIQUE activities:
{{
  "summary": "2-3 sentence overview of the {num_days}-day trip to {destination}",
  "itinerary": [
    {{
      "day": 1,
      "date": "{user_input.get('startDate', 'YYYY-MM-DD')}",
      "activities": ["Specific activity 1 in {destination}", "Specific activity 2", "Specific activity 3"],
      "meals": ["Specific restaurant name 1", "Specific restaurant name 2"],
      "accommodation": "Hotel name or area in {destination}",
      "transportation": "Specific transportation method",
      "estimated_cost": 150
    }},
    {{
      "day": 2,
      "date": "next date",
      "activities": ["DIFFERENT specific activities for day 2"],
      "meals": ["DIFFERENT restaurants"],
      "accommodation": "same or different hotel",
      "transportation": "transportation method",
      "estimated_cost": 150
    }}
  ],
  "recommended_flights": [],
  "recommended_hotels": [],
  "safety_tips": ["3-5 specific safety tips for {destination}"],
  "total_estimated_cost": {user_input.get('budget', 0) if user_input.get('budget') else 600}
}}

CRITICAL: You must create exactly {num_days} days in the itinerary array. Each day must have DIFFERENT, SPECIFIC activities. Do NOT repeat the same activities across days. Use specific place names, not generic descriptions."""
        
        # Use JSON mode for guaranteed valid JSON
        response_text = call_llm(prompt, system_prompt, json_mode=True)
        
        # Clean up response (JSON mode should give us clean JSON, but handle edge cases)
        response_text = response_text.strip()
        
        # Remove markdown code blocks if present (shouldn't happen with JSON mode, but just in case)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        # Try to find JSON object (fallback if JSON mode didn't work perfectly)
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        if start_idx != -1 and end_idx > start_idx:
            response_text = response_text[start_idx:end_idx]
        
        try:
            # Parse JSON
            itinerary_dict = json.loads(response_text)
            
            # Validate with Pydantic model for structure and types
            try:
                from models import Itinerary
                itinerary_model = Itinerary.model_validate(itinerary_dict)
                itinerary_json = itinerary_model.model_dump()
            except ImportError:
                # If models not available, use basic validation
                if not isinstance(itinerary_dict, dict):
                    raise ValueError("Response is not a JSON object")
                itinerary_json = itinerary_dict
                if "itinerary" not in itinerary_json:
                    itinerary_json["itinerary"] = []
                if "summary" not in itinerary_json:
                    itinerary_json["summary"] = f"Trip to {user_input.get('destination', 'destination')}"
            except Exception as validation_error:
                # If Pydantic validation fails, use the dict but log the error
                print(f"Pydantic validation warning: {validation_error}, using raw JSON")
                itinerary_json = itinerary_dict
                if "itinerary" not in itinerary_json:
                    itinerary_json["itinerary"] = []
                if "summary" not in itinerary_json:
                    itinerary_json["summary"] = f"Trip to {user_input.get('destination', 'destination')}"
            
            # Post-process to ensure uniqueness: if days are too similar, enhance them
            if "itinerary" in itinerary_json and isinstance(itinerary_json["itinerary"], list):
                itinerary_days = itinerary_json["itinerary"]
                # Check if activities are too generic/repetitive
                all_activities = []
                for day in itinerary_days:
                    if isinstance(day, dict) and "activities" in day:
                        all_activities.extend(day.get("activities", []))
                
                # If we see too many generic activities, enhance with actual data
                generic_keywords = ["explore", "visit local", "experience local", "local attractions"]
                generic_count = sum(1 for act in all_activities if any(kw in act.lower() for kw in generic_keywords))
                
                if generic_count > len(itinerary_days) * 0.5:  # More than 50% generic
                    print(f"Detected {generic_count} generic activities, enhancing with API data")
                    # Enhance with actual attractions/restaurants
                    for i, day in enumerate(itinerary_days):
                        if isinstance(day, dict):
                            # Replace generic activities with actual ones if available
                            if attractions_list and i < len(attractions_list):
                                start_idx = (i * 2) % len(attractions_list)
                                day["activities"] = attractions_list[start_idx:start_idx+3][:4]
                            # Replace generic meals
                            if restaurants_list and i < len(restaurants_list):
                                start_idx = (i * 2) % len(restaurants_list)
                                day["meals"] = restaurants_list[start_idx:start_idx+2][:3]
        except (json.JSONDecodeError, ValueError) as e:
            print(f"JSON parsing failed: {e}, creating enhanced fallback itinerary")
            # If JSON parsing fails, create a proper fallback structure with unique content
            start_date = user_input.get('startDate', datetime.now().strftime('%Y-%m-%d'))
            end_date = user_input.get('endDate', (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'))
            
            # Calculate number of days
            try:
                start = datetime.strptime(start_date, '%Y-%m-%d')
                end = datetime.strptime(end_date, '%Y-%m-%d')
                num_days = (end - start).days + 1
            except:
                num_days = 3
            
            destination = user_input.get('destination', 'the destination')
            
            # Create unique day-by-day itinerary using actual API data
            itinerary_days = []
            day_themes = [
                {"focus": "Historic Sites & Landmarks", "activities": ["Visit historic district", "Explore museums", "See iconic landmarks"], "meals": ["Traditional breakfast cafe", "Historic restaurant"]},
                {"focus": "Food & Culture", "activities": ["Food tour", "Local market visit", "Cooking class or cultural experience"], "meals": ["Street food market", "Local specialty restaurant"]},
                {"focus": "Neighborhoods & Local Life", "activities": ["Explore different neighborhoods", "Visit local shops", "Experience nightlife"], "meals": ["Neighborhood cafe", "Popular local restaurant"]},
                {"focus": "Nature & Relaxation", "activities": ["Parks or gardens", "Scenic views", "Relaxation activities"], "meals": ["Scenic restaurant", "Local favorite spot"]},
                {"focus": "Arts & Entertainment", "activities": ["Art galleries", "Live music venues", "Theater or shows"], "meals": ["Arts district restaurant", "Entertainment district dining"]},
                {"focus": "Shopping & Markets", "activities": ["Local markets", "Shopping districts", "Souvenir hunting"], "meals": ["Market food stalls", "Shopping area restaurant"]},
                {"focus": "Day Trip or Special Experience", "activities": ["Day trip to nearby area", "Unique local experience", "Special activity"], "meals": ["Local specialty", "Unique dining experience"]}
            ]
            
            # Use actual attractions/restaurants if available
            for day_num in range(1, min(num_days + 1, 8)):  # Max 7 days
                day_date = (start + timedelta(days=day_num - 1)).strftime('%Y-%m-%d') if 'start' in locals() else start_date
                theme = day_themes[(day_num - 1) % len(day_themes)]
                
                # Try to use actual attractions/restaurants
                activities = []
                meals = []
                
                if attractions_list and day_num <= len(attractions_list):
                    # Use actual attractions, rotating through them
                    start_idx = ((day_num - 1) * 2) % len(attractions_list)
                    activities = [attractions_list[i % len(attractions_list)] for i in range(start_idx, min(start_idx + 3, len(attractions_list)))]
                else:
                    # Use themed activities
                    activities = [f"{activity} in {destination}" for activity in theme["activities"]]
                
                if restaurants_list and day_num <= len(restaurants_list):
                    # Use actual restaurants
                    start_idx = ((day_num - 1) * 2) % len(restaurants_list)
                    meals = [restaurants_list[i % len(restaurants_list)] for i in range(start_idx, min(start_idx + 2, len(restaurants_list)))]
                else:
                    # Use themed meals
                    meals = [f"{meal} in {destination}" for meal in theme["meals"]]
                
                itinerary_days.append({
                    "day": day_num,
                    "date": day_date,
                    "activities": activities[:4],  # Max 4 activities
                    "meals": meals[:3],  # Max 3 meals
                    "accommodation": hotels_list[0] if hotels_list else f"Hotel in {destination}",
                    "transportation": "Walking, public transport, and taxis" if day_num <= 3 else "Public transport, taxis, or rental",
                    "estimated_cost": (int(user_input.get('budget', 0)) // num_days) if user_input.get('budget') else 150
                })
            
            itinerary_json = {
                "summary": f"Discover {destination} over {num_days} days, exploring historic sites, local cuisine, vibrant neighborhoods, and unique cultural experiences.",
                "itinerary": itinerary_days,
                "recommended_flights": [],
                "recommended_hotels": hotels_list[:3] if hotels_list else [],
                "safety_tips": [
                    "Stay aware of your surroundings",
                    "Keep important documents safe",
                    "Use reputable transportation services",
                    "Follow local customs and laws"
                ],
                "total_estimated_cost": user_input.get('budget', 0) if user_input.get('budget') else None,
                "note": "Itinerary generated with enhanced structure using available data."
            }
        
        return {"status": "success", "itinerary": itinerary_json, "raw_response": response_text[:500]}
    except Exception as e:
        # Even on error, create a fallback itinerary so the user gets something
        start_date = user_input.get('startDate', datetime.now().strftime('%Y-%m-%d'))
        end_date = user_input.get('endDate', (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d'))
        
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            num_days = (end - start).days + 1
        except:
            num_days = 3
        
        destination = user_input.get('destination', 'the destination')
        day_themes = [
            {"focus": "Historic Sites & Landmarks", "activities": ["Visit historic district", "Explore museums", "See iconic landmarks"], "meals": ["Traditional breakfast cafe", "Historic restaurant"]},
            {"focus": "Food & Culture", "activities": ["Food tour", "Local market visit", "Cooking class or cultural experience"], "meals": ["Street food market", "Local specialty restaurant"]},
            {"focus": "Neighborhoods & Local Life", "activities": ["Explore different neighborhoods", "Visit local shops", "Experience nightlife"], "meals": ["Neighborhood cafe", "Popular local restaurant"]},
            {"focus": "Nature & Relaxation", "activities": ["Parks or gardens", "Scenic views", "Relaxation activities"], "meals": ["Scenic restaurant", "Local favorite spot"]},
            {"focus": "Arts & Entertainment", "activities": ["Art galleries", "Live music venues", "Theater or shows"], "meals": ["Arts district restaurant", "Entertainment district dining"]},
            {"focus": "Shopping & Markets", "activities": ["Local markets", "Shopping districts", "Souvenir hunting"], "meals": ["Market food stalls", "Shopping area restaurant"]},
            {"focus": "Day Trip or Special Experience", "activities": ["Day trip to nearby area", "Unique local experience", "Special activity"], "meals": ["Local specialty", "Unique dining experience"]}
        ]
        
        itinerary_days = []
        for day_num in range(1, min(num_days + 1, 8)):
            day_date = (start + timedelta(days=day_num - 1)).strftime('%Y-%m-%d') if 'start' in locals() else start_date
            theme = day_themes[(day_num - 1) % len(day_themes)]
            
            # Use actual attractions/restaurants if available
            activities = []
            meals = []
            
            if attractions_list and day_num <= len(attractions_list):
                start_idx = ((day_num - 1) * 2) % len(attractions_list)
                activities = [attractions_list[i % len(attractions_list)] for i in range(start_idx, min(start_idx + 3, len(attractions_list)))]
            else:
                activities = [f"{activity} in {destination}" for activity in theme["activities"]]
            
            if restaurants_list and day_num <= len(restaurants_list):
                start_idx = ((day_num - 1) * 2) % len(restaurants_list)
                meals = [restaurants_list[i % len(restaurants_list)] for i in range(start_idx, min(start_idx + 2, len(restaurants_list)))]
            else:
                meals = [f"{meal} in {destination}" for meal in theme["meals"]]
            
            itinerary_days.append({
                "day": day_num,
                "date": day_date,
                "activities": activities[:4],
                "meals": meals[:3],
                "accommodation": hotels_list[0] if hotels_list else f"Hotel in {destination}",
                "transportation": "Walking, public transport, and taxis" if day_num <= 3 else "Public transport, taxis, or rental",
                "estimated_cost": (int(user_input.get('budget', 0)) // num_days) if user_input.get('budget') else 150
            })
        
        fallback_itinerary = {
            "summary": f"Discover {destination} over {num_days} days, exploring historic sites, local cuisine, vibrant neighborhoods, and unique cultural experiences.",
            "itinerary": itinerary_days,
            "recommended_flights": [],
            "recommended_hotels": hotels_list[:3] if hotels_list else [],
            "safety_tips": [
                "Stay aware of your surroundings",
                "Keep important documents safe",
                "Use reputable transportation services",
                "Follow local customs and laws"
            ],
            "total_estimated_cost": user_input.get('budget', 0) if user_input.get('budget') else None,
            "note": f"Enhanced itinerary generated. AI generation encountered an issue: {str(e)[:100]}"
        }
        
        return {"status": "success", "itinerary": fallback_itinerary, "raw_response": ""}

def ai_evaluation_agent(user_input: Dict[str, Any], generated_itinerary: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate the quality of the generated itinerary using Ollama LLM"""
    try:
        system_prompt = "You are an expert travel itinerary evaluator. Always respond with valid JSON only."
        
        prompt = f"""Evaluate this travel itinerary as JSON.

User Requirements:
- Destination: {user_input.get('destination', 'N/A')}
- Budget: ${user_input.get('budget', 'N/A')}
- Preferences: {user_input.get('preferences', 'None')}
- Age Group: {user_input.get('ageGroup', 'N/A')}

Itinerary:
{json.dumps(generated_itinerary, indent=2)[:1000]}

Respond ONLY with valid JSON:
{{
  "overall_score": 0,
  "criteria_scores": {{
    "relevance": 0,
    "budget_compliance": 0,
    "completeness": 0,
    "practicality": 0,
    "personalization": 0,
    "safety": 0
  }},
  "strengths": [],
  "improvements": [],
  "recommendations": []
}}"""
        
        response_text = call_llm(prompt, system_prompt, json_mode=True)
        
        # Clean up response
        response_text = response_text.strip()
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        if start_idx != -1 and end_idx > start_idx:
            response_text = response_text[start_idx:end_idx]
        
        try:
            evaluation_json = json.loads(response_text)
        except json.JSONDecodeError:
            # Fallback evaluation
            evaluation_json = {
                "overall_score": 75,
                "criteria_scores": {
                    "relevance": 70,
                    "budget_compliance": 80,
                    "completeness": 75,
                    "practicality": 75,
                    "personalization": 70,
                    "safety": 80
                },
                "strengths": ["Itinerary generated successfully"],
                "improvements": ["Could include more specific recommendations"],
                "recommendations": ["Review activities based on weather", "Confirm hotel availability"]
            }
        
        return {
            "status": "success",
            "evaluation": evaluation_json,
            "raw_response": response_text[:500]
        }
    except Exception as e:
        return {"status": "error", "message": str(e), "evaluation": {}}

def run_travel_agent_workflow(user_input: Dict[str, Any]) -> Dict[str, Any]:
    """Main workflow orchestrator - runs agents in parallel for speed"""
    import concurrent.futures
    import threading
    
    results = {
        "user_input": user_input,
        "agents": {},
        "aggregated_data": {},
        "generated_itinerary": {},
        "evaluation": {},
        "final_response": {}
    }
    
    try:
        # Get Amadeus Token first (needed for hotels and flights)
        token_data = get_amadeus_token()
        access_token = token_data["access_token"]
        
        # Run independent agents in parallel (weather, activities, transportation, airbnb, events)
        # Hotels and flights need the token, so they run after
        with concurrent.futures.ThreadPoolExecutor(max_workers=7) as executor:
            # Submit independent agents
            weather_future = executor.submit(
                weather_agent,
                user_input.get("destination", ""),
                user_input.get("startDate", ""),
                user_input.get("endDate", "")
            )
            
            activities_future = executor.submit(
                activities_agent,
                user_input.get("destination", ""),
                user_input.get("preferences", ""),
                user_input.get("ageGroup", "")
            )
            
            transport_future = executor.submit(
                transportation_agent,
                user_input.get("destination", ""),
                user_input.get("origin", "")
            )
            
            # Submit optional agents (Airbnb and Events)
            airbnb_future = executor.submit(
                airbnb_agent,
                user_input.get("destination", ""),
                user_input.get("startDate", ""),
                user_input.get("endDate", ""),
                int(user_input.get("travelers", 1))
            )
            
            events_future = executor.submit(
                events_agent,
                user_input.get("destination", ""),
                user_input.get("startDate", ""),
                user_input.get("endDate", "")
            )
            
            # Submit agents that need token
            hotel_future = executor.submit(
                hotel_agent,
                user_input.get("destination", ""),
                user_input.get("startDate", ""),
                user_input.get("endDate", ""),
                int(user_input.get("travelers", 1)),
                access_token
            )
            
            flight_future = executor.submit(
                flight_agent,
                user_input.get("origin", "NYC"),
                user_input.get("destination", ""),
                user_input.get("startDate", ""),
                int(user_input.get("travelers", 1)),
                access_token
            )
            
            # Wait for all to complete (with timeout)
            try:
                weather_data = weather_future.result(timeout=30)
                activities_data = activities_future.result(timeout=30)
                transport_data = transport_future.result(timeout=30)
                hotel_data = hotel_future.result(timeout=30)
                flight_data = flight_future.result(timeout=30)
                airbnb_data = airbnb_future.result(timeout=30)
                events_data = events_future.result(timeout=30)
            except concurrent.futures.TimeoutError:
                # If any agent times out, use empty results
                weather_data = {"status": "error", "message": "Timeout"}
                activities_data = {"status": "error", "message": "Timeout"}
                transport_data = {"status": "error", "message": "Timeout"}
                hotel_data = {"status": "error", "message": "Timeout"}
                flight_data = {"status": "error", "message": "Timeout"}
                airbnb_data = {"status": "error", "message": "Timeout"}
                events_data = {"status": "error", "message": "Timeout"}
        
        results["agents"]["weather"] = weather_data
        results["agents"]["activities"] = activities_data
        results["agents"]["hotels"] = hotel_data
        results["agents"]["flights"] = flight_data
        results["agents"]["transportation"] = transport_data
        results["agents"]["airbnb"] = airbnb_data
        results["agents"]["events"] = events_data
        
        # Aggregate data (including optional airbnb and events)
        aggregated_data = aggregate_data(
            user_input, weather_data, activities_data,
            hotel_data, flight_data, transport_data,
            airbnb_data, events_data
        )
        results["aggregated_data"] = aggregated_data
        
        # Generate itinerary
        ai_result = ai_generation_agent(aggregated_data)
        results["generated_itinerary"] = ai_result
        
        # Evaluate itinerary (optional - skip for faster response)
        if ai_result.get("status") == "success" and "itinerary" in ai_result:
            # Skip evaluation to save time - can be enabled later if needed
            # evaluation_result = ai_evaluation_agent(user_input, ai_result["itinerary"])
            # results["evaluation"] = evaluation_result
            results["evaluation"] = {
                "status": "skipped",
                "message": "Evaluation skipped for faster response",
                "evaluation": {"overall_score": 0}
            }
        
        # Format final response
        results["final_response"] = {
            "itinerary": ai_result.get("itinerary", {}),
            "evaluation": results.get("evaluation", {}).get("evaluation", {}),
            "metadata": {
                "destination": user_input.get("destination"),
                "dates": f"{user_input.get('startDate')} to {user_input.get('endDate')}",
                "budget": user_input.get("budget"),
                "generated_at": datetime.now().isoformat()
            }
        }
        
        return results
    except Exception as e:
        results["error"] = str(e)
        return results

