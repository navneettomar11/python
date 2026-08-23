"""Custom tools used by the research agent."""

from bs4 import BeautifulSoup
from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchResults

# Built-in web search (list output includes real URLs the agent can scrape/cite)
search = DuckDuckGoSearchResults(output_format="list")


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


@tool
def get_crypto_price(coin_id: str, vs_currency: str = "usd") -> str:
    """Look up the current market price of a cryptocurrency via the CoinGecko API.

    Useful for questions about crypto prices or 24h price change, e.g.
    "What is the price of Bitcoin?" or "How much is Ethereum worth in EUR?".

    Args:
        coin_id: The CoinGecko coin id in lowercase, e.g. "bitcoin", "ethereum",
            "solana" — use the full name, not a ticker symbol like "BTC".
        vs_currency: Currency to price against, e.g. "usd", "eur", "gbp". Defaults to "usd".
    """
    import requests

    coin_id = coin_id.strip().lower()
    vs_currency = vs_currency.strip().lower()

    try:
        response = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={
                "ids": coin_id,
                "vs_currencies": vs_currency,
                "include_24hr_change": "true",
            },
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        entry = data.get(coin_id)
        if not entry or vs_currency not in entry:
            return (
                f"No price data found for coin_id='{coin_id}' in currency='{vs_currency}'. "
                "Make sure coin_id is a CoinGecko id (e.g. 'bitcoin', not 'BTC')."
            )

        price = entry[vs_currency]
        change = entry.get(f"{vs_currency}_24h_change")
        result = f"{coin_id.capitalize()}: {price} {vs_currency.upper()}"
        if change is not None:
            result += f" ({change:+.2f}% in 24h)"
        return result
    except requests.RequestException as e:
        return f"Error fetching price for {coin_id}: {e}"


# Export all tools for easy import elsewhere
ALL_TOOLS = [search_website, word_count, search, get_crypto_price]
