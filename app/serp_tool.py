import requests
from app.config import SERPAPI_API_KEY


def search_web(query: str) -> tuple[str, bool]:
    if not SERPAPI_API_KEY:
        return "SERPAPI_API_KEY is missing. Add it to your .env file.", False

    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_API_KEY,
        "num": 5,
    }

    try:
        response = requests.get(
            "https://serpapi.com/search",
            params=params,
            timeout=25,
        )
        response.raise_for_status()

        data = response.json()
        organic_results = data.get("organic_results", [])

        if not organic_results:
            return "No useful external search results found.", False

        formatted_results = []

        for result in organic_results[:5]:
            title = result.get("title", "No title")
            snippet = result.get("snippet", "No snippet")
            link = result.get("link", "No link")

            formatted_results.append(
                f"Title: {title}\nSnippet: {snippet}\nURL: {link}"
            )

        return "\n\n".join(formatted_results), True

    except Exception as error:
        return f"SERP search failed: {error}", False
