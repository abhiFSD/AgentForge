"""
Web Search Tool
Search the web using Brave Search API.
"""

import os
from typing import Dict, Any, Optional
import httpx

from app.tools.registry import register_tool, ToolParameter


@register_tool(
    name="web_search",
    description="Search the web for current information. Returns top search results with titles, URLs, and snippets.",
    parameters=[
        ToolParameter(
            name="query",
            type="string",
            description="The search query",
            required=True
        ),
        ToolParameter(
            name="count",
            type="number",
            description="Number of results to return (1-10). Default: 5",
            required=False,
            default=5
        ),
        ToolParameter(
            name="country",
            type="string",
            description="Country code for localized results (e.g., 'US', 'IN', 'GB'). Default: 'ALL'",
            required=False,
            default="ALL"
        )
    ],
    category="core"
)
async def web_search_handler(arguments: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Search the web using Brave Search API
    
    Args:
        arguments: Tool arguments (query, count, country)
        context: Additional context (brave_api_key)
    
    Returns:
        Dict with search results
    """
    query = arguments.get("query")
    count = min(int(arguments.get("count", 5)), 10)  # Max 10 results
    country = arguments.get("country", "ALL")
    
    if not query:
        raise ValueError("Search query is required")
    
    # Get API key from context or environment
    api_key = None
    if context:
        api_key = context.get("brave_api_key")
    
    if not api_key:
        api_key = os.getenv("BRAVE_API_KEY")
    
    if not api_key:
        raise ValueError("Brave Search API key not configured")
    
    # Call Brave Search API
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://api.search.brave.com/res/v1/web/search",
                headers={
                    "Accept": "application/json",
                    "X-Subscription-Token": api_key
                },
                params={
                    "q": query,
                    "count": count,
                    "country": country,
                    "search_lang": "en",
                    "safesearch": "moderate"
                },
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()
        
        # Extract results
        results = []
        web_results = data.get("web", {}).get("results", [])
        
        for item in web_results[:count]:
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "description": item.get("description", ""),
                "published": item.get("age", ""),
            })
        
        return {
            "query": query,
            "results": results,
            "total_results": len(results)
        }
    
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 429:
            raise ValueError("Search rate limit exceeded. Please try again later.")
        elif e.response.status_code == 401:
            raise ValueError("Invalid Brave Search API key")
        else:
            raise ValueError(f"Search API error: {e.response.status_code}")
    
    except httpx.TimeoutException:
        raise ValueError("Search request timed out")
    
    except Exception as e:
        raise ValueError(f"Failed to perform web search: {str(e)}")
