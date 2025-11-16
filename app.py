"""
Flask API Backend for Travel Agent
No data persistence - all requests are stateless
"""
from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
import os
from agents import run_travel_agent_workflow
import re
from datetime import datetime, timedelta
import json
import threading
import time

app = Flask(__name__, static_folder='static')
CORS(app)  # Enable CORS for frontend

# Health check endpoint
@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "message": "Travel Agent API is running"}), 200

# Chat endpoint - handles natural language queries
@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Chat endpoint that accepts natural language or structured input
    No data is saved - completely stateless
    """
    try:
        data = request.json
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({"error": "Message is required"}), 400
        
        # Try to extract structured data from natural language (optimized: regex-first)
        user_input = extract_travel_info_with_llm(message)
        
        # Early validation - fail fast if critical data missing
        if not user_input.get("destination"):
            return jsonify({
                "error": "Could not determine destination. Please specify a destination city.",
                "message": "I couldn't figure out where you want to go. Please try: 'Plan a trip to [city name]'"
            }), 400
        
        # Run the workflow (now parallelized)
        result = run_travel_agent_workflow(user_input)
        
        # Format response for chat
        if result.get("error"):
            return jsonify({
                "error": result["error"],
                "message": "Sorry, I encountered an error while planning your trip. Please try again."
            }), 500
        
        # Get itinerary from the right place - check multiple locations
        itinerary = result.get("final_response", {}).get("itinerary", {})
        
        # If empty or invalid, try generated_itinerary (this is where it usually is)
        if not itinerary or not isinstance(itinerary, dict) or len(itinerary) == 0:
            generated = result.get("generated_itinerary", {})
            if generated.get("status") == "success" and "itinerary" in generated:
                itinerary = generated.get("itinerary", {})
        
        # If still empty after checking both places, use fallback
        if not itinerary or not isinstance(itinerary, dict) or len(itinerary) == 0:
            # Create a basic itinerary structure as last resort
            itinerary = {
                "summary": f"Trip to {user_input.get('destination', 'destination')}",
                "itinerary": []
            }
        
        evaluation = result.get("final_response", {}).get("evaluation", {})
        
        # Create a friendly response
        response_text = format_chat_response(itinerary, evaluation)
        
        return jsonify({
            "response": response_text,
            "itinerary": itinerary,
            "evaluation": evaluation,
            "metadata": result.get("final_response", {}).get("metadata", {})
        }), 200
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"ERROR in /api/chat: {str(e)}")
        print(f"Traceback: {error_trace}")
        return jsonify({
            "error": str(e),
            "message": "An error occurred processing your request",
            "traceback": error_trace[-500:] if len(error_trace) > 500 else error_trace
        }), 500

# Structured endpoint - accepts JSON with all travel details
@app.route('/api/plan', methods=['POST'])
def plan():
    """
    Structured endpoint for travel planning
    Accepts JSON with destination, dates, budget, etc.
    No data is saved - completely stateless
    """
    try:
        user_input = request.json
        
        # Validate required fields
        required_fields = ['destination', 'startDate', 'endDate', 'budget']
        missing_fields = [field for field in required_fields if not user_input.get(field)]
        
        if missing_fields:
            return jsonify({
                "error": f"Missing required fields: {', '.join(missing_fields)}"
            }), 400
        
        # Set defaults
        user_input.setdefault('travelers', 1)
        user_input.setdefault('ageGroup', 'Adults (18-35)')
        user_input.setdefault('preferences', '')
        user_input.setdefault('origin', '')
        user_input.setdefault('specialOccasions', '')
        
        # Run the workflow
        result = run_travel_agent_workflow(user_input)
        
        if result.get("error"):
            return jsonify({"error": result["error"]}), 500
        
        return jsonify(result.get("final_response", {})), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def extract_travel_info_with_llm(message: str) -> dict:
    """Extract travel info - try regex first (fast), then LLM if needed (robust)"""
    # Strategy: Try regex first (instant), only use LLM if regex is ambiguous or fails
    regex_result = extract_travel_info(message)
    
    # Check if regex extraction is good enough
    # If we got a destination and it's not the default, we're probably good
    if regex_result.get("destination") and regex_result.get("destination") != "Paris":
        # Regex worked well, use it
        return regex_result
    
    # Regex might have failed or defaulted - try LLM for better accuracy
    try:
        from agents import call_llm
        import signal
        
        # Set a timeout for the LLM call (15 seconds max - shorter since regex already tried)
        def timeout_handler(signum, frame):
            raise TimeoutError("LLM extraction timed out")
        
        # Use signal for timeout (Unix only)
        try:
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(15)  # 15 second timeout (shorter)
            result = None
            try:
                result = _extract_with_llm_internal(message)
            finally:
                signal.alarm(0)  # Cancel alarm
            return result
        except (AttributeError, OSError):
            # Windows doesn't support SIGALRM, just try without timeout
            return _extract_with_llm_internal(message)
    except (TimeoutError, Exception) as e:
        # Fallback to regex result if LLM fails or times out
        print(f"LLM extraction failed: {e}, using regex result")
        return regex_result

def _extract_with_llm_internal(message: str) -> dict:
    """Internal LLM extraction function"""
    try:
        from agents import call_llm
        
        system_prompt = "You are a travel information extractor. Extract travel details from user messages and return ONLY valid JSON, no other text. IMPORTANT: Return ONLY the JSON object, no explanations."
        
        # Let LLM handle city name variations naturally - no hardcoded aliases
        prompt = f"""Extract travel info from: "{message}"

You understand city name variations naturally (e.g., "nola" = "New Orleans", "nyc" = "New York", "la" = "Los Angeles").
Return the full, proper city name in the destination field.

Return JSON only:
{{
  "destination": "city name (expand aliases)",
  "startDate": "YYYY-MM-DD or null",
  "endDate": "YYYY-MM-DD or null", 
  "budget": number or null,
  "travelers": number or 1,
  "preferences": "string or empty",
  "specialOccasions": "birthday/anniversary/etc or empty",
  "origin": "string or empty"
}}

Example: "birthday itinerary for nola" → {{"destination": "New Orleans", "specialOccasions": "birthday", ...}}
Now extract from: "{message}"
"""
        
        # Use JSON mode for structured extraction
        response = call_llm(prompt, system_prompt, json_mode=True)
        
        # Clean up response - remove markdown code blocks if present
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            response = response.split("```")[1].split("```")[0].strip()
        
        # Try to extract JSON from response if it's embedded in text
        import json
        import re
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', response, re.DOTALL)
        if json_match:
            response = json_match.group(0)
        
        # Parse JSON
        data = json.loads(response)
        
        # Handle variations in field names
        destination = data.get("destination") or data.get("city") or ""
        # Clean up destination (remove state/country if present)
        if "," in destination:
            destination = destination.split(",")[0].strip()
        # Remove common trailing words that shouldn't be part of city name
        destination = re.sub(r'\s+(And|From|To|In|On|At|The|A|An)\s*$', '', destination, flags=re.IGNORECASE).strip()
        
        # Handle specialOccasions variations
        special_occasions = data.get("specialOccasions") or data.get("specialOccurrences") or ""
        if isinstance(special_occasions, list):
            special_occasions = ", ".join(special_occasions)
        
        # Set defaults and validate dates
        from datetime import datetime, timedelta
        
        # Parse and validate dates
        start_date_str = data.get("startDate")
        end_date_str = data.get("endDate")
        
        # Parse dates
        try:
            if start_date_str:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
            else:
                start_date = datetime.now()
            
            if end_date_str:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
            else:
                end_date = start_date + timedelta(days=3)
            
            # Validate: end_date must be after start_date
            if end_date <= start_date:
                # If end_date is before or equal to start_date, add 3 days to start_date
                end_date = start_date + timedelta(days=3)
                print(f"WARNING: End date was before start date. Adjusted to {end_date.strftime('%Y-%m-%d')}")
            
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
        except (ValueError, TypeError) as e:
            # If date parsing fails, use defaults
            print(f"Date parsing error: {e}, using defaults")
            start_date = datetime.now()
            end_date = start_date + timedelta(days=3)
            start_date_str = start_date.strftime('%Y-%m-%d')
            end_date_str = end_date.strftime('%Y-%m-%d')
        
        result = {
            "destination": destination or "Paris",
            "startDate": start_date_str,
            "endDate": end_date_str,
            "budget": data.get("budget"),
            "travelers": data.get("travelers") or data.get("numTravelers") or 1,
            "preferences": data.get("preferences") or data.get("interests") or "",
            "specialOccasions": special_occasions,
            "origin": data.get("origin") or data.get("departureCity") or "",
            "ageGroup": "Adults (18-35)"
        }
        
        return result
        
    except Exception as e:
        # Fallback to regex if LLM fails
        print(f"LLM extraction failed: {e}, falling back to regex")
        return extract_travel_info(message)

def extract_travel_info(message: str) -> dict:
    """
    Extract travel information from natural language message
    Uses simple regex patterns - can be enhanced with NLP
    """
    message_lower = message.lower()
    
    # Extract destination using regex patterns (minimal - LLM handles variations)
    destination = None
    
    # Try regex patterns to extract city name - improved to avoid "my" and other false positives
    destination_patterns = [
        r'(?:to|in|visit|going to|travel to|trip to|trip for)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?(?:\s+[A-Z][a-z]+)?)',
        r'destination[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'trip to\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        r'(?:New Orleans|New York|Los Angeles|San Francisco|Las Vegas|New Orleans|NOLA)',
    ]
    for pattern in destination_patterns:
        match = re.search(pattern, message, re.IGNORECASE)
        if match:
            candidate = match.group(1).strip() if match.groups() else match.group(0).strip()
            # Skip common false positives
            if candidate.lower() not in ['my', 'me', 'i', 'we', 'us', 'our', 'the', 'a', 'an']:
                destination = candidate
                # Handle "New Orleans, LA" type destinations
                if ',' in destination:
                    destination = destination.split(',')[0].strip()
                # Remove common trailing words that shouldn't be part of city name
                destination = re.sub(r'\s+(And|From|To|In|On|At|The|A|An)\s*$', '', destination, flags=re.IGNORECASE).strip()
                # Normalize to title case
                destination = destination.title()
                break
    
    # Extract dates - improved patterns
    from dateutil import parser as date_parser
    
    # Try to find dates in various formats
    date_patterns = [
        r'(?:november|nov|december|dec|january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|october|oct)\s+(\d{1,2})(?:st|nd|rd|th)?',
        r'(\d{4}-\d{2}-\d{2})',
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
    ]
    dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, message, re.IGNORECASE)
        dates.extend(matches)
    
    # Try to parse dates from text
    start_date = None
    end_date = None
    
    # Look for "from X to Y" pattern first (most common) - improved to handle "from 20th november to 23rd november"
    range_match = re.search(r'(?:from|between|will be there from)\s+(\d{1,2})(?:st|nd|rd|th)?\s+(?:november|nov|december|dec|january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|october|oct)\s+(?:to|until|through|-)\s+(\d{1,2})(?:st|nd|rd|th)?\s+(?:november|nov|december|dec|january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|october|oct)', message, re.IGNORECASE)
    if range_match:
        start_day = int(range_match.group(1))
        end_day = int(range_match.group(2))
        # Extract month name
        month_match = re.search(r'(november|nov|december|dec|january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|october|oct)', message, re.IGNORECASE)
        if month_match:
            month_name = month_match.group(1).lower()
            month_map = {'jan': 1, 'january': 1, 'feb': 2, 'february': 2, 'mar': 3, 'march': 3,
                        'apr': 4, 'april': 4, 'may': 5, 'jun': 6, 'june': 6, 'jul': 7, 'july': 7,
                        'aug': 8, 'august': 8, 'sep': 9, 'september': 9, 'oct': 10, 'october': 10,
                        'nov': 11, 'november': 11, 'dec': 12, 'december': 12}
            month_num = month_map.get(month_name, 11)
            current_year = datetime.now().year
            # If the date is in the past, assume next year
            test_date = datetime(current_year, month_num, start_day)
            if test_date < datetime.now():
                current_year += 1
            start_date = f"{current_year}-{month_num:02d}-{start_day:02d}"
            end_date = f"{current_year}-{month_num:02d}-{end_day:02d}"
    
    # Look for "going on" or "arriving" or "starting" - improved pattern
    if not start_date:
        going_match = re.search(r'(?:going on|arriving|starting|leaving on|departing)\s+(?:november|nov|december|dec|january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|october|oct)\s+(\d{1,2})(?:st|nd|rd|th)?', message, re.IGNORECASE)
        if going_match:
            try:
                date_str = going_match.group(0).lower()
                month_map = {'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3,
                            'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6, 'july': 7, 'jul': 7,
                            'august': 8, 'aug': 8, 'september': 9, 'sep': 9, 'october': 10, 'oct': 10,
                            'november': 11, 'nov': 11, 'december': 12, 'dec': 12}
                for month_name, month_num in month_map.items():
                    if month_name in date_str:
                        day = int(going_match.group(1))
                        current_year = datetime.now().year
                        # If the date is in the past, assume next year
                        test_date = datetime(current_year, month_num, day)
                        if test_date < datetime.now():
                            current_year += 1
                        start_date = f"{current_year}-{month_num:02d}-{day:02d}"
                        break
            except Exception as e:
                pass
    
    # Look for "coming back" or "returning" or "ending"
    coming_back_match = re.search(r'(?:coming back|returning|ending|leaving|departing)\s+(?:november|nov|december|dec|january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sep|october|oct)\s+(\d{1,2})(?:st|nd|rd|th)?', message, re.IGNORECASE)
    if coming_back_match:
        try:
            date_str = coming_back_match.group(0).lower()
            month_map = {'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3,
                        'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'jun': 6, 'july': 7, 'jul': 7,
                        'august': 8, 'aug': 8, 'september': 9, 'sep': 9, 'october': 10, 'oct': 10,
                        'november': 11, 'nov': 11, 'december': 12, 'dec': 12}
            for month_name, month_num in month_map.items():
                if month_name in date_str:
                    day = int(coming_back_match.group(1))
                    current_year = datetime.now().year
                    # If the date is in the past, assume next year
                    test_date = datetime(current_year, month_num, day)
                    if test_date < datetime.now():
                        current_year += 1
                    end_date = f"{current_year}-{month_num:02d}-{day:02d}"
                    break
        except Exception as e:
            pass
    
    # Fallback to regex patterns
    if not start_date and len(dates) > 0:
        try:
            start_date = date_parser.parse(dates[0]).strftime('%Y-%m-%d')
        except:
            start_date = dates[0] if len(dates) > 0 else datetime.now().strftime('%Y-%m-%d')
    
    if not end_date and len(dates) > 1:
        try:
            end_date = date_parser.parse(dates[1]).strftime('%Y-%m-%d')
        except:
            end_date = dates[1] if len(dates) > 1 else (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
    
    # Final fallback
    if not start_date:
        start_date = datetime.now().strftime('%Y-%m-%d')
    if not end_date:
        end_date = (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
    
    # Validate dates: ensure end_date is after start_date
    try:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        if end_dt <= start_dt:
            # If end_date is before or equal to start_date, add 3 days to start_date
            end_dt = start_dt + timedelta(days=3)
            end_date = end_dt.strftime('%Y-%m-%d')
            print(f"WARNING: End date was before start date. Adjusted to {end_date}")
    except (ValueError, TypeError):
        # If parsing fails, ensure we have valid dates
        start_date = datetime.now().strftime('%Y-%m-%d')
        end_date = (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
    
    # Extract budget - look for explicit budget keyword first to avoid dates
    # This must come AFTER date extraction to avoid conflicts
    budget = None  # No default - user must specify
    budget_match = re.search(r'(?:budget|spend|spending|cost|budget is|don\'?t want to spend|won\'?t spend|spending limit)[:\s]+(?:is\s+)?(?:no more than\s+)?(?:more than\s+)?\$?\s*(\d+(?:,\d{3})*)', message, re.IGNORECASE)
    if budget_match:
        budget = int(budget_match.group(1).replace(',', ''))
    else:
        # Try standalone $ amount, but make sure it's not part of a date
        # Look for $ followed by number, but not if preceded by date words
        dollar_amounts = re.finditer(r'\$\s*(\d+(?:,\d{3})*)', message)
        for match in dollar_amounts:
            # Check if this $ amount is not near date indicators
            start_pos = match.start()
            context = message[max(0, start_pos-20):min(len(message), start_pos+30)].lower()
            # If context doesn't contain date words, use this amount
            if not any(word in context for word in ['st', 'nd', 'rd', 'th', 'november', 'december', 'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october']):
                budget = int(match.group(1).replace(',', ''))
                break
    
    # Extract travelers
    travelers_match = re.search(r'(\d+)\s*(?:people|travelers|persons|guests)', message_lower)
    travelers = int(travelers_match.group(1)) if travelers_match else 1
    
    # Extract preferences
    preferences = []
    if 'museum' in message_lower or 'museums' in message_lower:
        preferences.append('museums')
    if 'food' in message_lower or 'restaurant' in message_lower or 'dining' in message_lower:
        preferences.append('food')
    if 'art' in message_lower or 'gallery' in message_lower:
        preferences.append('art')
    if 'beach' in message_lower or 'beaches' in message_lower:
        preferences.append('beaches')
    if 'hiking' in message_lower or 'outdoor' in message_lower:
        preferences.append('outdoor activities')
    
    # Extract special occasions
    special_occasions = ""
    if 'birthday' in message_lower:
        # Try to extract age
        age_match = re.search(r'(\d+)(?:st|nd|rd|th)?\s+birthday', message_lower)
        if age_match:
            special_occasions = f"{age_match.group(1)}th birthday"
        else:
            special_occasions = "birthday"
    if 'anniversary' in message_lower:
        special_occasions = "anniversary" if not special_occasions else f"{special_occasions}, anniversary"
    if 'honeymoon' in message_lower:
        special_occasions = "honeymoon" if not special_occasions else f"{special_occasions}, honeymoon"
    
    return {
        "destination": destination or "Paris",  # Default if not found
        "startDate": start_date,
        "endDate": end_date,
        "budget": budget,
        "travelers": travelers,
        "ageGroup": "Adults (18-35)",
        "preferences": ", ".join(preferences) if preferences else "",
        "origin": "",
        "specialOccasions": special_occasions
    }

def format_chat_response(itinerary: dict, evaluation: dict) -> str:
    """Format the itinerary and evaluation into a friendly chat response"""
    if not itinerary or not isinstance(itinerary, dict):
        return "I've generated your travel itinerary! However, I had some trouble formatting it. Please check the detailed response in the itinerary field."
    
    # Check if it's a valid itinerary dict (not just raw_response)
    if len(itinerary) == 1 and "raw_response" in itinerary:
        return "I've generated your travel itinerary! However, I had some trouble formatting it. Please check the detailed response in the itinerary field."
    
    response_parts = []
    
    # Summary
    summary = itinerary.get("summary") or itinerary.get("Summary") or ""
    if summary:
        response_parts.append(f"📋 **Trip Summary:**\n{summary}\n")
    
    # Itinerary days
    itinerary_days = itinerary.get("itinerary") or itinerary.get("Itinerary") or []
    if isinstance(itinerary_days, list) and len(itinerary_days) > 0:
        response_parts.append("🗓️ **Day-by-Day Itinerary:**\n")
        for day in itinerary_days[:7]:  # Limit to 7 days
            if isinstance(day, dict):
                day_num = day.get("day") or day.get("Day") or "?"
                date = day.get("date") or day.get("Date") or ""
                activities = day.get("activities") or day.get("Activities") or []
                meals = day.get("meals") or day.get("Meals") or []
                
                day_str = f"**Day {day_num}"
                if date:
                    day_str += f" ({date})"
                day_str += ":**\n"
                
                if isinstance(activities, list) and len(activities) > 0:
                    day_str += "  • Activities: " + ", ".join(activities[:5]) + "\n"
                
                if isinstance(meals, list) and len(meals) > 0:
                    day_str += "  • Meals: " + ", ".join(meals[:3]) + "\n"
                
                if day_str.strip():
                    response_parts.append(day_str + "\n")
    
    # Budget
    cost = itinerary.get("total_estimated_cost") or itinerary.get("totalEstimatedCost") or itinerary.get("TotalEstimatedCost")
    if cost:
        response_parts.append(f"\n💰 **Estimated Total Cost:** ${cost}")
    
    # Safety tips
    safety_tips = itinerary.get("safety_tips") or itinerary.get("safetyTips") or itinerary.get("SafetyTips") or []
    if isinstance(safety_tips, list) and len(safety_tips) > 0:
        response_parts.append("\n⚠️ **Safety Tips:**\n")
        for tip in safety_tips[:5]:
            response_parts.append(f"  • {tip}\n")
    
    # Evaluation score
    if isinstance(evaluation, dict) and "overall_score" in evaluation and evaluation.get("overall_score", 0) > 0:
        score = evaluation.get("overall_score", 0)
        response_parts.append(f"\n⭐ **Itinerary Quality Score:** {score}/100")
    
    return "\n".join(response_parts) if response_parts else "✅ Your travel itinerary has been generated! Check the detailed itinerary below."

# Serve static files (frontend)
@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))  # Changed to 5001 to avoid AirPlay conflict on macOS
    print(f"🚀 Starting Travel Agent API on http://0.0.0.0:{port}")
    print(f"📱 Open your browser at http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)

