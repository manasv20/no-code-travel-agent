"""
Pydantic models for structured data validation
Ensures consistent data structures from LLM responses
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ItineraryDay(BaseModel):
    """Model for a single day in the itinerary"""
    day: int = Field(..., description="Day number (1, 2, 3, etc.)")
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    activities: List[str] = Field(default_factory=list, description="List of activities for the day")
    meals: List[str] = Field(default_factory=list, description="List of meal/restaurant recommendations")
    accommodation: Optional[str] = Field(None, description="Accommodation information")
    transportation: Optional[str] = Field(None, description="Transportation method")
    estimated_cost: Optional[float] = Field(None, description="Estimated cost for the day")


class FlightRecommendation(BaseModel):
    """Model for flight recommendations"""
    airline: Optional[str] = None
    price: Optional[str] = None
    duration: Optional[str] = None
    departure: Optional[str] = None
    arrival: Optional[str] = None


class HotelRecommendation(BaseModel):
    """Model for hotel recommendations"""
    name: Optional[str] = None
    price: Optional[str] = None
    rating: Optional[str] = None
    location: Optional[str] = None


class Itinerary(BaseModel):
    """Main itinerary model - validates the complete structure"""
    summary: str = Field(..., description="Brief overview of the trip")
    itinerary: List[ItineraryDay] = Field(default_factory=list, description="Day-by-day itinerary")
    recommended_flights: List[FlightRecommendation] = Field(default_factory=list, description="Recommended flights")
    recommended_hotels: List[HotelRecommendation] = Field(default_factory=list, description="Recommended hotels")
    safety_tips: List[str] = Field(default_factory=list, description="Safety tips for the destination")
    total_estimated_cost: Optional[float] = Field(None, description="Total estimated cost for the trip")
    
    class Config:
        # Allow extra fields in case LLM adds something unexpected
        extra = "ignore"


class TravelInfo(BaseModel):
    """Model for extracted travel information"""
    destination: str = Field(..., description="Destination city")
    startDate: str = Field(..., description="Start date in YYYY-MM-DD format")
    endDate: str = Field(..., description="End date in YYYY-MM-DD format")
    budget: Optional[float] = Field(None, description="Budget in dollars")
    travelers: int = Field(default=1, description="Number of travelers")
    preferences: str = Field(default="", description="Travel preferences")
    origin: str = Field(default="", description="Origin city")
    specialOccasions: str = Field(default="", description="Special occasions")
    ageGroup: str = Field(default="Adults (18-35)", description="Age group")

