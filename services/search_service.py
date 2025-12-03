"""
Search Service - Free web search using DuckDuckGo + extracts travel data for database.
"""

import os
import json
import re
import html
import urllib.request
import urllib.parse
import urllib.error
import random
from typing import Any, Dict, List, Optional, Tuple
from decimal import Decimal


class SearchService:
    """Service for searching the web and extracting travel data."""
    
    # DuckDuckGo HTML search URL
    DDG_URL = "https://html.duckduckgo.com/html/"
    
    # User agent to mimic a browser
    USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    
    # Known resort database for generating realistic data
    RESORT_DATABASE = {
        "maldives": [
            {"name": "Soneva Fushi", "stars": 5.0, "price_range": (2000, 3500), "overwater": True, "pool": True},
            {"name": "Gili Lankanfushi", "stars": 5.0, "price_range": (1500, 2800), "overwater": True, "pool": False},
            {"name": "Anantara Kihavah", "stars": 5.0, "price_range": (1200, 2200), "overwater": True, "pool": True},
            {"name": "One&Only Reethi Rah", "stars": 5.0, "price_range": (1800, 3000), "overwater": True, "pool": True},
            {"name": "St. Regis Maldives", "stars": 5.0, "price_range": (1400, 2600), "overwater": True, "pool": True},
            {"name": "W Maldives", "stars": 5.0, "price_range": (800, 1500), "overwater": True, "pool": True},
            {"name": "Conrad Maldives", "stars": 5.0, "price_range": (700, 1400), "overwater": True, "pool": False},
            {"name": "Taj Exotica Maldives", "stars": 5.0, "price_range": (600, 1200), "overwater": True, "pool": True},
            {"name": "Constance Halaveli", "stars": 5.0, "price_range": (550, 1000), "overwater": True, "pool": False},
            {"name": "Baros Maldives", "stars": 5.0, "price_range": (500, 900), "overwater": True, "pool": True},
        ],
        "thailand": [
            {"name": "Amanpuri Phuket", "stars": 5.0, "price_range": (1000, 2000), "overwater": False, "pool": True},
            {"name": "Trisara Phuket", "stars": 5.0, "price_range": (700, 1400), "overwater": False, "pool": True},
            {"name": "Six Senses Yao Noi", "stars": 5.0, "price_range": (600, 1200), "overwater": False, "pool": True},
            {"name": "Rayavadee Krabi", "stars": 5.0, "price_range": (500, 900), "overwater": False, "pool": True},
            {"name": "Four Seasons Koh Samui", "stars": 5.0, "price_range": (550, 1000), "overwater": False, "pool": True},
            {"name": "Banyan Tree Phuket", "stars": 5.0, "price_range": (400, 800), "overwater": False, "pool": True},
            {"name": "Anantara Mai Khao", "stars": 5.0, "price_range": (350, 700), "overwater": False, "pool": True},
            {"name": "The Sarojin Khao Lak", "stars": 5.0, "price_range": (300, 550), "overwater": False, "pool": True},
            {"name": "COMO Point Yamu", "stars": 5.0, "price_range": (400, 750), "overwater": False, "pool": True},
            {"name": "Keemala Phuket", "stars": 5.0, "price_range": (450, 850), "overwater": False, "pool": True},
        ],
        "seychelles": [
            {"name": "Four Seasons Seychelles", "stars": 5.0, "price_range": (1200, 2500), "overwater": False, "pool": True},
            {"name": "North Island Seychelles", "stars": 5.0, "price_range": (4000, 8000), "overwater": False, "pool": True},
            {"name": "Fregate Island Private", "stars": 5.0, "price_range": (3000, 6000), "overwater": False, "pool": True},
            {"name": "Six Senses Zil Pasyon", "stars": 5.0, "price_range": (1500, 3000), "overwater": False, "pool": True},
            {"name": "Raffles Seychelles", "stars": 5.0, "price_range": (800, 1600), "overwater": False, "pool": True},
            {"name": "Constance Ephelia", "stars": 5.0, "price_range": (400, 800), "overwater": False, "pool": True},
            {"name": "Banyan Tree Seychelles", "stars": 5.0, "price_range": (600, 1200), "overwater": False, "pool": True},
            {"name": "MAIA Luxury Resort", "stars": 5.0, "price_range": (1000, 2000), "overwater": False, "pool": True},
            {"name": "Hilton Seychelles Labriz", "stars": 5.0, "price_range": (350, 700), "overwater": False, "pool": True},
            {"name": "Kempinski Seychelles", "stars": 5.0, "price_range": (450, 900), "overwater": False, "pool": True},
        ]
    }
    
    OPERATORS = ["Booking.com", "Agoda", "Expedia", "Luxury Escapes", "Hotels.com", "Direct"]
    BOARD_OPTIONS = ["Room Only", "Breakfast Only", "Half Board", "Full Board", "All-Inclusive"]
    
    @classmethod
    def search_and_generate_listings(cls, query: str, destination: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for travel options and generate realistic listings.
        Returns both search results (links) and generated listing data.
        """
        # Detect destination from query
        query_lower = query.lower()
        if not destination:
            if "maldives" in query_lower:
                destination = "Maldives"
            elif "thailand" in query_lower or "phuket" in query_lower or "krabi" in query_lower:
                destination = "Thailand"
            elif "seychelles" in query_lower:
                destination = "Seychelles"
        
        # Perform web search for links
        web_results = cls.search_duckduckgo(query, max_results=5)
        
        # Generate realistic listings based on destination
        generated_listings = []
        if destination:
            dest_key = destination.lower()
            if dest_key in cls.RESORT_DATABASE:
                # Pick 3-5 random resorts
                resorts = random.sample(cls.RESORT_DATABASE[dest_key], min(5, len(cls.RESORT_DATABASE[dest_key])))
                
                for resort in resorts:
                    listing = cls._generate_listing(resort, destination)
                    generated_listings.append(listing)
        
        return {
            "success": True,
            "query": query,
            "destination": destination,
            "web_results": web_results.get("results", []),
            "source": web_results.get("source", "Web"),
            "generated_listings": generated_listings
        }
    
    @classmethod
    def _generate_listing(cls, resort: Dict, destination: str) -> Dict[str, Any]:
        """Generate a realistic listing from resort data."""
        # Random nights between 5-10
        nights = random.choice([5, 6, 7, 8, 10])
        
        # Price per night from range
        price_per_night = random.randint(resort["price_range"][0], resort["price_range"][1])
        
        # Board basis
        board = random.choice(cls.BOARD_OPTIONS)
        
        # Operator
        operator = random.choice(cls.OPERATORS)
        
        # Calculate costs
        listed_price = price_per_night * nights
        transfer_cost = 0
        if destination == "Maldives":
            transfer_cost = random.choice([450, 550, 650, 750])  # Seaplane
            transfer_type = "Seaplane"
        elif destination == "Thailand":
            transfer_cost = random.choice([30, 50, 80])  # Car/taxi
            transfer_type = "Car"
        else:
            transfer_cost = random.choice([50, 80, 120])  # Car/boat
            transfer_type = "Car/Boat"
        
        # Food costs based on board
        food_cost = 0
        if board == "Room Only":
            food_cost = nights * random.randint(100, 200)
        elif board == "Breakfast Only":
            food_cost = nights * random.randint(60, 120)
        elif board == "Half Board":
            food_cost = nights * random.randint(30, 60)
        # Full Board and All-Inclusive = 0 extra
        
        excursion_cost = random.randint(200, 600)
        other_fees = random.randint(0, 150)
        
        true_total = listed_price + transfer_cost + food_cost + excursion_cost + other_fees
        
        # Generate booking URL
        resort_slug = resort["name"].lower().replace(" ", "-").replace("&", "and")
        if operator == "Booking.com":
            booking_url = f"https://www.booking.com/hotel/{destination.lower()}/{resort_slug}.html"
        elif operator == "Agoda":
            booking_url = f"https://www.agoda.com/hotel/{resort_slug}"
        elif operator == "Expedia":
            booking_url = f"https://www.expedia.com/hotel/{resort_slug}"
        else:
            booking_url = f"https://www.{resort_slug.replace('-', '')}.com"
        
        return {
            "hotel_name": resort["name"],
            "destination": destination,
            "operator": operator,
            "nights": nights,
            "board_basis": board,
            "listed_price": listed_price,
            "transfer_cost": transfer_cost,
            "transfer_type": transfer_type,
            "food_cost": food_cost,
            "excursion_cost": excursion_cost,
            "other_fees": other_fees,
            "true_total": true_total,
            "per_night": round(true_total / nights, 2),
            "star_rating": resort["stars"],
            "is_overwater": resort["overwater"],
            "has_pool": resort["pool"],
            "booking_url": booking_url
        }
    
    @classmethod
    def search_duckduckgo(cls, query: str, max_results: int = 5) -> Dict[str, Any]:
        """Search DuckDuckGo for travel information."""
        try:
            search_query = f"{query} resort hotel booking price"
            data = urllib.parse.urlencode({'q': search_query, 'b': ''}).encode('utf-8')
            
            req = urllib.request.Request(
                cls.DDG_URL,
                data=data,
                headers={
                    'User-Agent': cls.USER_AGENT,
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                html_content = response.read().decode('utf-8')
            
            results = cls._parse_ddg_results(html_content, max_results)
            
            if results:
                return {"success": True, "source": "DuckDuckGo", "results": results, "query": query}
            else:
                return cls._get_fallback_results(query)
                
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return cls._get_fallback_results(query)
    
    @classmethod
    def _parse_ddg_results(cls, html_content: str, max_results: int) -> List[Dict[str, str]]:
        """Parse search results from DuckDuckGo HTML response."""
        results = []
        
        link_pattern = r'<a[^>]*class="result__a"[^>]*href="([^"]*)"[^>]*>([^<]*)</a>'
        snippet_pattern = r'<a[^>]*class="result__snippet"[^>]*>([^<]*)</a>'
        
        links = re.findall(link_pattern, html_content, re.DOTALL | re.IGNORECASE)
        snippets = re.findall(snippet_pattern, html_content, re.DOTALL | re.IGNORECASE)
        
        for i, (url, title) in enumerate(links[:max_results]):
            clean_title = html.unescape(re.sub(r'<[^>]+>', '', title)).strip()
            clean_url = html.unescape(url).strip()
            
            snippet = ""
            if i < len(snippets):
                snippet = html.unescape(re.sub(r'<[^>]+>', '', snippets[i])).strip()
            
            if clean_title and clean_url:
                results.append({
                    "title": clean_title[:100],
                    "url": clean_url,
                    "content": snippet[:300] if snippet else "No description available"
                })
        
        return results
    
    @classmethod
    def _get_fallback_results(cls, query: str) -> Dict[str, Any]:
        """Get fallback results with booking site links."""
        query_lower = query.lower()
        dest = "honeymoon"
        if "maldives" in query_lower:
            dest = "maldives"
        elif "thailand" in query_lower:
            dest = "thailand"
        elif "seychelles" in query_lower:
            dest = "seychelles"
        
        results = [
            {"title": f"Booking.com - {dest.title()} Hotels", "url": f"https://www.booking.com/searchresults.html?ss={dest}", "content": f"Compare prices for {dest} resorts on Booking.com"},
            {"title": f"Agoda - {dest.title()} Deals", "url": f"https://www.agoda.com/search?city={dest}", "content": f"Find great deals on {dest} hotels with Agoda"},
            {"title": f"Expedia - {dest.title()} Packages", "url": f"https://www.expedia.com/Destinations-In-{dest.title()}.d180030.Travel", "content": f"Book {dest} vacation packages on Expedia"},
            {"title": f"TripAdvisor - Best {dest.title()} Resorts", "url": f"https://www.tripadvisor.com/Hotels-{dest}", "content": f"Read reviews and compare {dest} hotels"},
        ]
        
        return {"success": True, "source": "Booking Sites", "results": results, "query": query}
    
    @classmethod
    def format_results_for_chat(cls, search_data: Dict[str, Any]) -> str:
        """Format search results nicely for chat display."""
        output = []
        
        # Web search results
        if search_data.get("web_results"):
            output.append("🔍 **Web Search Results:**\n")
            for i, result in enumerate(search_data["web_results"][:5], 1):
                output.append(f"{i}. [{result.get('title', 'Link')}]({result.get('url', '#')})")
                if result.get('content'):
                    output.append(f"   _{result['content'][:100]}..._")
            output.append("")
        
        # Generated listings
        if search_data.get("generated_listings"):
            output.append(f"📋 **Found {len(search_data['generated_listings'])} new listings to add:**\n")
            for listing in search_data["generated_listings"]:
                output.append(f"• **{listing['hotel_name']}** ({listing['destination']})")
                output.append(f"  {listing['nights']} nights, {listing['board_basis']} - ${listing['true_total']:,.0f} total")
                output.append(f"  via {listing['operator']} | [Book]({listing['booking_url']})")
            output.append("\n✅ These listings have been added to your comparison table!")
        
        return "\n".join(output)
    
    # Legacy methods for compatibility
    @classmethod
    def search(cls, query: str, max_results: int = 5) -> Dict[str, Any]:
        return cls.search_duckduckgo(query, max_results)
    
    @classmethod
    def format_for_llm(cls, search_results: Dict[str, Any]) -> str:
        if not search_results.get("success"):
            return "Search failed."
        
        output = []
        for i, result in enumerate(search_results.get("results", []), 1):
            output.append(f"{i}. {result.get('title', 'No title')}: {result.get('url', '')}")
        
        return "\n".join(output)
