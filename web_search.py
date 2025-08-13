from googleapiclient.discovery import build
import config


def web_search(q: str, num=3):
    """
    Perform web search using Google Custom Search API
    
    Args:
        q (str): Search query
        num (int): Number of results to return (max 10)
    
    Returns:
        list: List of tuples (title, link, snippet)
    """
    try:
        service = build("customsearch", "v1", developerKey=config.GOOGLE_API_KEY)
        res = service.cse().list(q=q, cx=config.GOOGLE_CX, num=num).execute()
        items = res.get("items", [])
        return [(it["title"], it["link"], it["snippet"]) for it in items]
    except Exception as e:
        print(f"Web search error: {e}")
        return []


def search_with_fallback(query, max_results=3):
    """
    Enhanced web search with error handling and fallback
    
    Args:
        query (str): Search query
        max_results (int): Maximum number of results
    
    Returns:
        list: List of search results
    """
    results = web_search(query, max_results)
    
    if not results:
        # Fallback search with different terms
        fallback_query = query.split()[0] if query.split() else query
        results = web_search(fallback_query, max_results)
    
    return results


if __name__ == "__main__":
    # Test web search functionality
    test_query = "Python programming"
    results = web_search(test_query)
    
    print(f"Search results for '{test_query}':")
    for i, (title, link, snippet) in enumerate(results, 1):
        print(f"{i}. {title}")
        print(f"   URL: {link}")
        print(f"   Snippet: {snippet[:100]}...")
        print()
