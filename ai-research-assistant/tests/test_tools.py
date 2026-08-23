"""Tests for src.tools."""

import requests

from src.tools import ALL_TOOLS, get_crypto_price, search, search_website, word_count


# ─────────────────────────────────────
# Tool registration
# ─────────────────────────────────────
def test_all_tools_contains_expected_tools():
    """ALL_TOOLS must expose every tool the agent needs to be able to call."""
    names = {t.name for t in ALL_TOOLS}
    assert names == {
        "search_website",
        "word_count",
        "duckduckgo_results_json",
        "get_crypto_price",
    }
    assert search in ALL_TOOLS


# ─────────────────────────────────────
# word_count
# ─────────────────────────────────────
def test_word_count_with_multiple_words_returns_expected_count():
    """Test normal usage."""
    assert word_count.invoke({"text": "hello world foo"}) == 3


def test_word_count_with_empty_string_returns_zero():
    """Test boundary condition."""
    assert word_count.invoke({"text": ""}) == 0


def test_word_count_collapses_repeated_whitespace():
    """Extra whitespace between words should not inflate the count."""
    assert word_count.invoke({"text": "  hello   world  "}) == 2


# ─────────────────────────────────────
# search_website
# ─────────────────────────────────────
def test_search_website_with_valid_url_returns_stripped_text(mocker):
    """Script/style/nav/footer/header tags should be stripped from the result."""
    html = """
    <html><body>
        <nav>Nav link</nav>
        <header>Site header</header>
        <script>var x = 1;</script>
        <style>body { color: red; }</style>
        <main>Real article content</main>
        <footer>Copyright footer</footer>
    </body></html>
    """
    mock_response = mocker.Mock()
    mock_response.text = html
    mock_response.raise_for_status = mocker.Mock()
    mocker.patch("requests.get", return_value=mock_response)

    result = search_website.invoke({"url": "https://example.com/article"})

    assert "Real article content" in result
    assert "Nav link" not in result
    assert "Site header" not in result
    assert "Copyright footer" not in result
    assert "var x = 1" not in result


def test_search_website_truncates_to_5000_chars(mocker):
    """Test boundary condition: output must never exceed 5000 chars."""
    long_html = f"<html><body><p>{'word ' * 2000}</p></body></html>"
    mock_response = mocker.Mock()
    mock_response.text = long_html
    mock_response.raise_for_status = mocker.Mock()
    mocker.patch("requests.get", return_value=mock_response)

    result = search_website.invoke({"url": "https://example.com/long"})

    assert len(result) <= 5000


def test_search_website_returns_error_message_on_request_exception(mocker):
    """Test error handling when the target URL can't be reached."""
    mocker.patch(
        "requests.get",
        side_effect=requests.RequestException("Connection refused"),
    )

    result = search_website.invoke({"url": "https://unreachable.example.com"})

    assert "Error scraping" in result
    assert "https://unreachable.example.com" in result
    assert "Connection refused" in result


def test_search_website_returns_error_message_on_http_error(mocker):
    """Test error handling for non-2xx responses (e.g. 404)."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError("404 Client Error")
    mocker.patch("requests.get", return_value=mock_response)

    result = search_website.invoke({"url": "https://example.com/missing"})

    assert "Error scraping" in result
    assert "404 Client Error" in result


# ─────────────────────────────────────
# get_crypto_price
# ─────────────────────────────────────
def test_get_crypto_price_with_valid_coin_returns_formatted_price(mocker):
    """Test normal usage: a known coin id returns price and 24h change."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status = mocker.Mock()
    mock_response.json.return_value = {
        "bitcoin": {"usd": 76213, "usd_24h_change": -1.51}
    }
    mocker.patch("requests.get", return_value=mock_response)

    result = get_crypto_price.invoke({"coin_id": "bitcoin"})

    assert result == "Bitcoin: 76213 USD (-1.51% in 24h)"


def test_get_crypto_price_defaults_to_usd(mocker):
    """vs_currency should default to 'usd' when not provided."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status = mocker.Mock()
    mock_response.json.return_value = {
        "ethereum": {"usd": 2405.71, "usd_24h_change": -1.13}
    }
    mock_get = mocker.patch("requests.get", return_value=mock_response)

    get_crypto_price.invoke({"coin_id": "ethereum"})

    assert mock_get.call_args.kwargs["params"]["vs_currencies"] == "usd"


def test_get_crypto_price_normalizes_case_and_whitespace(mocker):
    """coin_id/vs_currency should be lowercased and stripped before the request."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status = mocker.Mock()
    mock_response.json.return_value = {"bitcoin": {"eur": 70000.0}}
    mock_get = mocker.patch("requests.get", return_value=mock_response)

    result = get_crypto_price.invoke({"coin_id": " BITCOIN ", "vs_currency": " EUR "})

    assert mock_get.call_args.kwargs["params"]["ids"] == "bitcoin"
    assert mock_get.call_args.kwargs["params"]["vs_currencies"] == "eur"
    assert "Bitcoin: 70000.0 EUR" in result


def test_get_crypto_price_with_unknown_coin_returns_helpful_message(mocker):
    """Test error path: CoinGecko returns an empty object for unknown ids."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status = mocker.Mock()
    mock_response.json.return_value = {}
    mocker.patch("requests.get", return_value=mock_response)

    result = get_crypto_price.invoke({"coin_id": "not-a-real-coin"})

    assert "No price data found" in result
    assert "not-a-real-coin" in result


def test_get_crypto_price_with_missing_currency_returns_helpful_message(mocker):
    """Test error path: coin exists but not priced in the requested currency."""
    mock_response = mocker.Mock()
    mock_response.raise_for_status = mocker.Mock()
    mock_response.json.return_value = {"bitcoin": {"usd": 76213}}
    mocker.patch("requests.get", return_value=mock_response)

    result = get_crypto_price.invoke({"coin_id": "bitcoin", "vs_currency": "zzz"})

    assert "No price data found" in result


def test_get_crypto_price_returns_error_message_on_request_exception(mocker):
    """Test error handling when the CoinGecko API is unreachable."""
    mocker.patch(
        "requests.get",
        side_effect=requests.RequestException("timed out"),
    )

    result = get_crypto_price.invoke({"coin_id": "bitcoin"})

    assert "Error fetching price for bitcoin" in result
    assert "timed out" in result
