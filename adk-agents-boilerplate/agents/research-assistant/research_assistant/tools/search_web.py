"""Search the web for information"""

import os
import logging

import requests

logger = logging.getLogger(__name__)


def search_web(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Search the web for information.
    
    Args:
        query: Search query
        max_results: Maximum number of results
        
    Returns:
        List of search results with title, url, and snippet
    """
    try:
        # Implementation depends on chosen search provider
        
        import requests
        response = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": os.getenv("SERPER_API_KEY")},
            json={"q": query, "num": max_results}
        )
        results = response.json().get("organic", [])
        return [
            {
                "title": r.get("title"),
                "url": r.get("link"),
                "snippet": r.get("snippet")
            }
            for r in results[:max_results]
        ]
        
    except Exception as e:
        logger.error(f"Web search error: {str(e)}")
        return []