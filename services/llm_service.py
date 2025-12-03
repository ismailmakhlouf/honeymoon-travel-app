"""
LLM Service - Uses Databricks Foundation Models for AI-powered chat.
"""

import os
import json
import urllib.request
import urllib.parse
import urllib.error
import base64
from typing import Any, Dict, List, Optional


class LLMService:
    """Service for interacting with Databricks Foundation Models."""
    
    _instance: Optional["LLMService"] = None
    _token: Optional[str] = None
    
    # System prompt for the travel assistant
    SYSTEM_PROMPT = """You are a travel assistant for honeymoon planning across Maldives, Thailand, and Seychelles.

CRITICAL: You MUST ALWAYS respond with a JSON object. No other format is acceptable.

Response format:
{"message": "Your friendly response here", "action": "ACTION_TYPE", "filters": {...}}

ACTION TYPES:
- "filter" - Filter the table. Use with filters object.
- "sort" - Sort results. Use filters: {"by": "price"} or {"by": "per_night"}
- "reset" - Clear all filters and show all options
- "search" - When user asks to search web
- "info" - General information/advice (no table changes)

FILTERS (for action="filter"):
- destination: "Maldives", "Thailand", or "Seychelles"
- max_price: number (e.g., 10000)
- min_price: number
- amenity: "overwater", "beachfront", "pool", "jacuzzi"
- board_basis: "breakfast", "half board", "full board", "all-inclusive"

EXAMPLES:
User: "Show me Maldives options"
{"message": "Here are the Maldives options! 🏝️", "action": "filter", "filters": {"destination": "Maldives"}}

User: "Show overwater villas"
{"message": "Filtering for overwater villas!", "action": "filter", "filters": {"amenity": "overwater"}}

User: "Under $10000"
{"message": "Showing options under $10,000", "action": "filter", "filters": {"max_price": 10000}}

User: "Sort by price"
{"message": "Sorted by price, lowest first", "action": "sort", "filters": {"by": "price"}}

User: "Show all"
{"message": "Showing all options!", "action": "reset", "filters": {}}

User: "What's the best value?"
{"message": "For best value, I recommend Thailand options - great luxury at lower prices than Maldives!", "action": "info", "filters": {}}

ALWAYS respond with valid JSON only. No markdown, no extra text."""

    def __new__(cls) -> "LLMService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def _clean_env(self, value: Optional[str]) -> Optional[str]:
        """Strip quotes from environment variable values."""
        if value is None:
            return None
        return value.strip("'\"")
    
    def _get_oauth_token(self) -> str:
        """Get OAuth token using client credentials grant (M2M auth)."""
        if self._token is not None:
            return self._token
        
        host = self._clean_env(os.getenv("DATABRICKS_HOST")).rstrip("/")
        client_id = self._clean_env(os.getenv("DATABRICKS_CLIENT_ID"))
        client_secret = self._clean_env(os.getenv("DATABRICKS_CLIENT_SECRET"))
        
        # OAuth token endpoint
        token_url = f"{host}/oidc/v1/token"
        
        # Prepare credentials (Basic auth header)
        credentials = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
        
        # Request body
        data = urllib.parse.urlencode({
            "grant_type": "client_credentials",
            "scope": "all-apis"
        }).encode('utf-8')
        
        req = urllib.request.Request(
            token_url,
            data=data,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded"
            },
            method="POST"
        )
        
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                self._token = result.get("access_token")
                print(f"✓ OAuth token obtained successfully")
                return self._token
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else str(e)
            print(f"OAuth token error: {e.code} - {error_body}")
            raise
        except Exception as e:
            print(f"OAuth token error: {e}")
            raise

    @classmethod
    def chat(cls, user_message: str, context: Optional[str] = None, search_results: Optional[str] = None) -> Dict[str, Any]:
        """
        Send a message to the LLM and get a response.
        
        Args:
            user_message: The user's message
            context: Optional context about current data/filters
            search_results: Optional web search results to include
            
        Returns:
            Dict with 'response' text and optional 'action' details
        """
        instance = cls()
        
        # Build the messages
        messages = [
            {"role": "system", "content": cls.SYSTEM_PROMPT}
        ]
        
        # Add context if provided
        if context:
            messages.append({
                "role": "user", 
                "content": f"[Context about available data: {context}]"
            })
            messages.append({
                "role": "assistant",
                "content": "I understand the context. How can I help you?"
            })
        
        # Add search results if provided
        if search_results:
            messages.append({
                "role": "user",
                "content": f"[Search results: {search_results}]"
            })
            messages.append({
                "role": "assistant",
                "content": "I've reviewed the search results. What would you like to know?"
            })
        
        messages.append({"role": "user", "content": user_message})
        
        try:
            # Get the host and token
            host = instance._clean_env(os.getenv("DATABRICKS_HOST")).rstrip("/")
            token = instance._get_oauth_token()
            
            # Build the endpoint URL
            endpoint_url = f"{host}/serving-endpoints/databricks-meta-llama-3-3-70b-instruct/invocations"
            
            # Prepare the request payload
            payload = json.dumps({
                "messages": messages,
                "max_tokens": 800,
                "temperature": 0.7
            }).encode('utf-8')
            
            # Make the request
            req = urllib.request.Request(
                endpoint_url,
                data=payload,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
            
            # Extract the response text
            # Handle different response formats
            if "choices" in result:
                response_text = result["choices"][0]["message"]["content"]
            elif "predictions" in result:
                response_text = result["predictions"][0]
            else:
                response_text = str(result)
            
            print(f"LLM Raw Response: {response_text[:500]}")
            
            # Try to parse JSON from response
            action = None
            filters = None
            message = response_text
            
            # Method 1: Try parsing entire response as JSON
            try:
                parsed = json.loads(response_text.strip())
                message = parsed.get("message", response_text)
                action = parsed.get("action")
                filters = parsed.get("filters", {})
                print(f"✓ Parsed JSON: action={action}, filters={filters}")
            except json.JSONDecodeError:
                # Method 2: Look for JSON block in markdown
                if "```json" in response_text:
                    try:
                        json_start = response_text.index("```json") + 7
                        json_end = response_text.index("```", json_start)
                        json_str = response_text[json_start:json_end].strip()
                        parsed = json.loads(json_str)
                        message = parsed.get("message", response_text[:response_text.index("```json")].strip())
                        action = parsed.get("action")
                        filters = parsed.get("filters", {})
                        print(f"✓ Parsed markdown JSON: action={action}, filters={filters}")
                    except (ValueError, json.JSONDecodeError) as e:
                        print(f"JSON parse error: {e}")
                # Method 3: Try to find JSON anywhere in response
                elif "{" in response_text and "}" in response_text:
                    try:
                        start = response_text.index("{")
                        end = response_text.rindex("}") + 1
                        json_str = response_text[start:end]
                        parsed = json.loads(json_str)
                        message = parsed.get("message", "Done!")
                        action = parsed.get("action")
                        filters = parsed.get("filters", {})
                        print(f"✓ Extracted JSON: action={action}, filters={filters}")
                    except (ValueError, json.JSONDecodeError) as e:
                        print(f"JSON extraction error: {e}")
            
            return {
                "response": message if message else "Done!",
                "action": action,
                "filters": filters
            }
            
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else str(e)
            print(f"LLM HTTP Error: {e.code} - {error_body}")
            return {
                "response": f"I'm having trouble connecting to the AI service. Error: {e.code}\n\nYou can still use simple commands like 'show Maldives' or 'sort by price'.",
                "action": None,
                "filters": None,
                "error": str(e)
            }
        except Exception as e:
            print(f"LLM Error: {e}")
            return {
                "response": f"I'm having trouble connecting to the AI service. Error: {str(e)}\n\nYou can still use simple commands like 'show Maldives' or 'sort by price'.",
                "action": None,
                "filters": None,
                "error": str(e)
            }

    @classmethod
    def should_search(cls, message: str) -> bool:
        """Determine if we should search the web for this query."""
        search_keywords = [
            "search", "find", "look up", "check", "current", "latest",
            "price", "deal", "booking", "agoda", "expedia", "hotels.com"
        ]
        message_lower = message.lower()
        return any(kw in message_lower for kw in search_keywords)
