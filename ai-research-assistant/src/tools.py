"""Custom tools used by the research agent."""
from bs4 import BeautifulSoup
from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun


# Built-in web search
search = DuckDuckGoSearchRun()

@tool
def search_website(url: str) -> str:
    """Scrape and extract the main text content from a website URL.

    Useful for reading articles, blog posts, or documentation pages.
    """
    import requests

    try:
        headers = {"User-Agent": "Mozilla/5.0 (Research Agent)"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        # Remove junk
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        # Truncate to keep context window manageable
        return text[:5000]
    except requests.RequestException as e:
        print(f"An error occurred while trying to access {url}: {e}")
        return f"Error scraping {url}: {e}"


@tool
def word_count(text: str) -> int:
    """Count the number of words in a text. Useful for report length checks."""
    return len(text.split())

# Export all tools for easy import elsewhere
ALL_TOOLS = [search_website, word_count, search]