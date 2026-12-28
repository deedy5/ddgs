"""Offline tests for Yahoo text search."""

from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from ddgs.engines.yahoo import Yahoo


def test_yahoo_search_preferences() -> None:
    """Reused engines must apply the current preferences before each request."""
    engine = Yahoo()
    client = engine.http_client.client
    for region, safe, host, lang, vm in (
        ("fr-fr", "on", "fr.search.yahoo.com", "fr", "r"),
        ("us-en", "off", "search.yahoo.com", "en", "p"),
        ("us-es", "moderate", "search.yahoo.com", "es", "i"),
        ("gb-en", "on", "uk.search.yahoo.com", "en", "r"),
        ("zz-zz", "off", "search.yahoo.com", "any", "p"),
    ):
        with patch.object(engine.http_client, "request") as request:
            request.return_value.status_code = 204
            engine.search("weather", region=region, safesearch=safe)

        url = request.call_args.args[1]
        assert urlsplit(url).hostname == host
        preferences = parse_qs(client.get_cookies(url)["sB"])
        assert preferences["vm"] == [vm]
        assert preferences["vl"] == [f"lang_{lang}"]
