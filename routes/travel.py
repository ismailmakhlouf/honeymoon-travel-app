"""
Travel Routes - API endpoints for honeymoon travel planning.
"""

import os
import traceback
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.travel_planner import TravelPlanner
from services.llm_service import LLMService
from services.search_service import SearchService


router = APIRouter(prefix="/api/travel", tags=["travel"])


def log_error(e: Exception) -> str:
    """Log full traceback and return error message."""
    print("=" * 60)
    print("ERROR TRACEBACK:")
    print(traceback.format_exc())
    print("=" * 60)
    return str(e)


# Pydantic models for request/response
class PreferencesUpdate(BaseModel):
    weight_cost: float
    weight_luxury: float
    weight_accessibility: float
    weight_points_value: float


class TravelOptionCreate(BaseModel):
    option_name: str
    operator_id: Optional[int] = None
    destination_id: Optional[int] = None
    accommodation_id: Optional[int] = None
    is_bundle: bool = False
    listed_price_usd: float
    nights: int
    board_basis: str = "Room Only"
    includes_transfers: bool = False
    transfer_cost_usd: float = 0
    includes_breakfast: bool = False
    includes_half_board: bool = False
    includes_full_board: bool = False
    includes_all_inclusive: bool = False
    estimated_food_cost_usd: float = 0
    estimated_excursion_cost_usd: float = 0
    other_hidden_fees_usd: float = 0


class LoyaltyProgramCreate(BaseModel):
    program_name: str
    program_type: str = "other"
    provider: str = ""
    current_points_balance: int = 0
    points_value_usd: float = 0.01
    earn_rate_per_dollar: float = 1.0
    redemption_rate: float = 0.01
    annual_fee_usd: float = 0


# Routes
@router.post("/initialize")
def initialize_database():
    """Initialize database schema and seed sample data."""
    try:
        TravelPlanner.initialize_schema()
        TravelPlanner.seed_sample_data()
        return {"message": "Database initialized and seeded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/options")
def get_travel_options() -> List[Dict[str, Any]]:
    """Get all travel options with full details."""
    try:
        return TravelPlanner.get_all_travel_options()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.post("/options")
def create_travel_option(option: TravelOptionCreate) -> Dict[str, Any]:
    """Create a new travel option."""
    try:
        return TravelPlanner.add_travel_option(option.model_dump())
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/comparison")
def get_comparison_table() -> List[Dict[str, Any]]:
    """Get normalized apples-to-apples comparison table."""
    try:
        return TravelPlanner.get_comparison_table()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/scores")
def get_weighted_scores() -> List[Dict[str, Any]]:
    """Get weighted scores for all travel options."""
    try:
        return TravelPlanner.calculate_scores()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/promotions")
def get_promotions() -> List[Dict[str, Any]]:
    """Get all promotions with verification status."""
    try:
        return TravelPlanner.get_promotions()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/destinations")
def get_destinations() -> List[Dict[str, Any]]:
    """Get all available destinations."""
    try:
        return TravelPlanner.get_destinations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/operators")
def get_operators() -> List[Dict[str, Any]]:
    """Get all travel operators."""
    try:
        return TravelPlanner.get_operators()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/loyalty")
def get_loyalty_programs() -> List[Dict[str, Any]]:
    """Get all loyalty programs."""
    try:
        return TravelPlanner.get_loyalty_programs()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.post("/loyalty")
def create_loyalty_program(program: LoyaltyProgramCreate) -> Dict[str, Any]:
    """Add a new loyalty program."""
    try:
        return TravelPlanner.add_loyalty_program(program.model_dump())
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.get("/preferences")
def get_preferences() -> Dict[str, Any]:
    """Get user preferences for scoring."""
    try:
        return TravelPlanner.get_user_preferences()
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


@router.put("/preferences")
def update_preferences(prefs: PreferencesUpdate) -> Dict[str, Any]:
    """Update user preferences for weighted scoring."""
    try:
        # Validate weights sum to 1.0
        total = prefs.weight_cost + prefs.weight_luxury + prefs.weight_accessibility + prefs.weight_points_value
        if abs(total - 1.0) > 0.01:
            raise HTTPException(status_code=400, detail=f"Weights must sum to 1.0, got {total}")
        
        return TravelPlanner.update_preferences(
            prefs.weight_cost,
            prefs.weight_luxury,
            prefs.weight_accessibility,
            prefs.weight_points_value
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    action: Optional[str] = None
    data: Optional[Any] = None
    filters: Optional[Dict[str, Any]] = None


@router.post("/chat")
def process_chat_command(msg: ChatMessage) -> ChatResponse:
    """Process natural language commands using LLM for the travel planner."""
    try:
        import re
        message = msg.message.strip()
        message_lower = message.lower()
        
        # Get all data for context
        all_options = TravelPlanner.get_comparison_table()
        
        # Debug: print available destinations
        destinations_in_db = set(o.get("destination", "Unknown") for o in all_options)
        print(f"Available destinations in DB: {destinations_in_db}")
        print(f"Total options in DB: {len(all_options)}")
        
        # Build context about current data
        context = f"""Available travel options ({len(all_options)} total):
Destinations: Maldives, Thailand, Seychelles
Price range: ${min(float(o.get('true_total', 0)) for o in all_options):,.0f} - ${max(float(o.get('true_total', 0)) for o in all_options):,.0f}
"""
        
        # Check if we need to search the web
        search_results_text = None
        if LLMService.should_search(message):
            # Perform web search
            search_results = SearchService.search(message)
            if search_results.get("success"):
                search_results_text = SearchService.format_for_llm(search_results)
        
        # Try LLM first
        try:
            llm_response = LLMService.chat(message, context, search_results_text)
            
            response_text = llm_response.get("response", "")
            action = llm_response.get("action")
            filters = llm_response.get("filters", {})
            data = None
            
            # Apply filters if LLM returned them
            if action == "filter" and filters:
                filtered = all_options
                if filters.get("destination"):
                    dest = filters["destination"]
                    filtered = [o for o in filtered if dest.lower() in (o.get("destination", "") or "").lower()]
                if filters.get("max_price"):
                    max_p = float(filters["max_price"])
                    filtered = [o for o in filtered if float(o.get("true_total", 0)) <= max_p]
                if filters.get("min_price"):
                    min_p = float(filters["min_price"])
                    filtered = [o for o in filtered if float(o.get("true_total", 0)) >= min_p]
                if filters.get("amenity"):
                    amenity = filters["amenity"].lower()
                    # Check multiple fields for amenity matches
                    def has_amenity(opt):
                        searchable = " ".join([
                            str(opt.get("amenities", "") or ""),
                            str(opt.get("location_type", "") or ""),
                            str(opt.get("hotel", "") or ""),
                            str(opt.get("option_name", "") or ""),
                            "overwater" if opt.get("is_overwater") else "",
                            "beachfront" if opt.get("is_beachfront") else "",
                            "pool" if opt.get("has_private_pool") else "",
                            "jacuzzi" if opt.get("has_jacuzzi") else ""
                        ]).lower()
                        return amenity in searchable
                    filtered = [o for o in filtered if has_amenity(o)]
                if filters.get("board_basis"):
                    board = filters["board_basis"].lower()
                    filtered = [o for o in filtered if board in (o.get("board_basis", "") or "").lower()]
                data = filtered
                if not response_text:
                    response_text = f"Found {len(filtered)} matching options."
                else:
                    response_text = f"{response_text} ({len(filtered)} results)"
            
            elif action == "sort":
                sort_by = filters.get("by", "price")
                if sort_by == "price":
                    data = sorted(all_options, key=lambda x: float(x.get("true_total", 0)))
                elif sort_by == "per_night":
                    data = sorted(all_options, key=lambda x: float(x.get("per_night", 0)))
                else:
                    data = sorted(all_options, key=lambda x: float(x.get("true_total", 0)))
            
            elif action == "reset":
                data = all_options
            
            elif action == "search" and search_results_text:
                # Include search results in response
                if not response_text:
                    response_text = f"Here's what I found:\n\n{search_results_text}"
            
            return ChatResponse(
                response=response_text,
                action=action,
                data=data,
                filters=filters
            )
            
        except Exception as llm_error:
            print(f"LLM Error: {llm_error}")
            # Fall back to simple keyword matching
            pass
        
        # FALLBACK: Simple keyword matching if LLM fails
        response = ""
        action = None
        data = None
        filters = {}
        
        # FILTER BY DESTINATION
        if any(d in message_lower for d in ["maldives", "thailand", "seychelles"]):
            dest = None
            if "maldives" in message_lower:
                dest = "Maldives"
            elif "thailand" in message_lower:
                dest = "Thailand"
            elif "seychelles" in message_lower:
                dest = "Seychelles"
            
            if dest:
                # Case-insensitive matching
                filtered = [o for o in all_options if dest.lower() in (o.get("destination", "") or "").lower()]
                filters["destination"] = dest
                action = "filter"
                data = filtered
                if len(filtered) == 0:
                    response = f"🏝️ No {dest} options found in database. Click 'Initialize Data' in the app to load sample data, or use the Add Listing form to add your own."
                else:
                    response = f"🏝️ Showing {len(filtered)} options in {dest}."
        
        # FILTER BY AMENITY
        elif any(a in message_lower for a in ["overwater", "beachfront", "pool", "jacuzzi"]):
            amenity = None
            if "overwater" in message_lower:
                amenity = "overwater"
            elif "beachfront" in message_lower:
                amenity = "beachfront"
            elif "pool" in message_lower:
                amenity = "pool"
            elif "jacuzzi" in message_lower:
                amenity = "jacuzzi"
            
            def has_amenity(opt):
                searchable = " ".join([
                    str(opt.get("amenities", "") or ""),
                    str(opt.get("location_type", "") or ""),
                    str(opt.get("hotel", "") or ""),
                    str(opt.get("option_name", "") or ""),
                    "overwater" if opt.get("is_overwater") else "",
                    "beachfront" if opt.get("is_beachfront") else "",
                    "pool" if opt.get("has_private_pool") else "",
                    "jacuzzi" if opt.get("has_jacuzzi") else ""
                ]).lower()
                return amenity in searchable
            
            filtered = [o for o in all_options if has_amenity(o)]
            filters["amenity"] = amenity
            action = "filter"
            data = filtered
            response = f"🏨 Showing {len(filtered)} options with {amenity}."
        
        # FILTER BY PRICE
        elif "under" in message_lower or "below" in message_lower or "less than" in message_lower:
            match = re.search(r'(\d[\d,]*)', message)
            if match:
                price = int(match.group(1).replace(",", ""))
                filtered = [o for o in all_options if float(o.get("true_total", 0)) < price]
                filters["max_price"] = price
                action = "filter"
                data = filtered
                response = f"💰 Showing {len(filtered)} options under ${price:,}."
        
        # SORT BY PRICE
        elif "sort" in message_lower and "price" in message_lower:
            data = sorted(all_options, key=lambda x: float(x.get("true_total", 0)))
            action = "sort"
            filters["by"] = "price"
            response = "📊 Sorted by price (lowest first)."
        
        # SHOW ALL / CLEAR FILTERS
        elif "show all" in message_lower or "clear" in message_lower or "reset" in message_lower:
            action = "reset"
            data = all_options
            response = "🔄 Showing all options. Filters cleared."
        
        # SEARCH WEB AND ADD TO DATABASE
        elif "search" in message_lower or "find" in message_lower or "look up" in message_lower or "new" in message_lower:
            # Detect destination from message
            destination = None
            if "maldives" in message_lower:
                destination = "Maldives"
            elif "thailand" in message_lower or "phuket" in message_lower:
                destination = "Thailand"
            elif "seychelles" in message_lower:
                destination = "Seychelles"
            
            # Search and generate listings
            search_data = SearchService.search_and_generate_listings(message, destination)
            
            # Add generated listings to database
            if search_data.get("generated_listings"):
                add_result = TravelPlanner.add_listings_from_search(search_data["generated_listings"])
                print(f"Added {add_result.get('added', 0)} new listings to database")
            
            # Format response with links
            response = SearchService.format_results_for_chat(search_data)
            action = "search"
            
            # Refresh the data to show new listings
            data = TravelPlanner.get_comparison_table()
        
        # Default response
        else:
            response = """I'm your AI travel assistant! I can help you:

🏝️ **Filter**: "Show Maldives options" or "Under $10,000"
🔍 **Search Web**: "Search for Soneva Fushi prices" or "Find deals on Booking.com"
💡 **Recommend**: "What's the best value?" or "Most luxurious options"
🔄 **Reset**: "Show all" or "Clear filters"

I'm powered by AI, so feel free to ask naturally!"""
            action = "info"
        
        return ChatResponse(
            response=response,
            action=action,
            data=data,
            filters=filters
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=log_error(e))

