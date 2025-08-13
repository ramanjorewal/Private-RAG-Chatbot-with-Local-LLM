from googleapiclient.discovery import build
import config
import requests
import json


def wikipedia_search(q: str, num=3):
    """
    Search Wikipedia using Wikipedia API (no API key required)
    
    Args:
        q (str): Search query
        num (int): Number of results to return
    
    Returns:
        list: List of tuples (title, link, snippet)
    """
    try:
        # Search Wikipedia
        search_url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": q,
            "srlimit": num
        }
        
        response = requests.get(search_url, params=params, timeout=10)
        data = response.json()
        
        if "query" not in data or "search" not in data["query"]:
            return []
        
        results = []
        for item in data["query"]["search"]:
            title = item["title"]
            page_id = item["pageid"]
            snippet = item["snippet"].replace("<span class=\"searchmatch\">", "").replace("</span>", "")
            
            # Get the full page content for better snippets
            content_params = {
                "action": "query",
                "format": "json",
                "prop": "extracts",
                "exintro": True,
                "explaintext": True,
                "pageids": page_id
            }
            
            content_response = requests.get(search_url, params=content_params, timeout=10)
            content_data = content_response.json()
            
            if "query" in content_data and "pages" in content_data["query"]:
                page_data = content_data["query"]["pages"][str(page_id)]
                if "extract" in page_data:
                    snippet = page_data["extract"][:300] + "..." if len(page_data["extract"]) > 300 else page_data["extract"]
            
            link = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
            results.append((title, link, snippet))
        
        return results
    except Exception as e:
        print(f"Wikipedia search error: {e}")
        return []


def web_search(q: str, num=5):
    """
    Perform web search using Google Custom Search API
    Falls back to Wikipedia API if Google API is not configured
    Optimized for Wikipedia and StackOverflow content
    
    Args:
        q (str): Search query
        num (int): Number of results to return (max 10)
    
    Returns:
        list: List of tuples (title, link, snippet)
    """
    try:
        # Check if API key is configured
        if not config.GOOGLE_API_KEY or config.GOOGLE_API_KEY == "your_google_api_key_here":
            print("Google API key not configured. Using Wikipedia API fallback...")
            return wikipedia_search(q, num)
            
        # Check if Custom Search Engine ID is configured
        if not config.GOOGLE_CX or config.GOOGLE_CX == "your_google_custom_search_engine_id_here":
            print("Google Custom Search Engine ID not configured. Using Wikipedia API fallback...")
            return wikipedia_search(q, num)
            
        # Enhance query for better Wikipedia and StackOverflow results
        enhanced_query = q
        
        # Add site-specific searches if the query seems technical
        technical_terms = ['python', 'javascript', 'java', 'c++', 'programming', 'code', 'error', 'bug', 'function', 'class', 'api', 'database', 'algorithm']
        if any(term in q.lower() for term in technical_terms):
            # For technical questions, prioritize StackOverflow
            enhanced_query = f"{q} site:stackoverflow.com"
        else:
            # For general questions, prioritize Wikipedia
            enhanced_query = f"{q} site:wikipedia.org"
            
        service = build("customsearch", "v1", developerKey=config.GOOGLE_API_KEY)
        res = service.cse().list(q=enhanced_query, cx=config.GOOGLE_CX, num=num).execute()
        items = res.get("items", [])
        
        if not items:
            # If no results with site restriction, try general search
            print(f"No site-specific results found, trying general search for: {q}")
            res = service.cse().list(q=q, cx=config.GOOGLE_CX, num=num).execute()
            items = res.get("items", [])
        
        if not items:
            print(f"No Google search results found, trying Wikipedia API for: {q}")
            return wikipedia_search(q, num)
            
        return [(it["title"], it["link"], it["snippet"]) for it in items]
    except Exception as e:
        print(f"Google web search error: {e}")
        print("Falling back to Wikipedia API...")
        return wikipedia_search(q, num)
