"""Yahoo search engine."""

from collections.abc import Mapping
from secrets import token_urlsafe
from typing import Any, ClassVar
from urllib.parse import unquote_plus

from ddgs.base import BaseSearchEngine
from ddgs.results import TextResult

# Yahoo uses special subdomains for some countries.
_COUNTRIES = {
    "ar",
    "at",
    "au",
    "be",
    "br",
    "ca",
    "ch",
    "cl",
    "co",
    "de",
    "dk",
    "fi",
    "fr",
    "gr",
    "id",
    "ie",
    "in",
    "it",
    "mx",
    "nl",
    "no",
    "nz",
    "pe",
    "ph",
    "pl",
    "ro",
    "se",
    "sg",
    "th",
    "tr",
    "uk",
    "ve",
    "vn",
    "za",
}
_SUBDOMAINS = {"gb": "uk", "es": "espanol", "my": "malaysia"}
_LANGUAGES = {
    "ar",
    "bg",
    "cs",
    "da",
    "de",
    "el",
    "en",
    "es",
    "et",
    "fi",
    "fr",
    "he",
    "hr",
    "hu",
    "it",
    "ja",
    "ko",
    "lt",
    "lv",
    "nl",
    "no",
    "pl",
    "pt",
    "ro",
    "ru",
    "sk",
    "sl",
    "sv",
    "th",
    "tr",
}


def extract_url(u: str) -> str:
    """Sanitize url."""
    t = u.split("/RU=", 1)[1]
    return unquote_plus(t.split("/RK=", 1)[0].split("/RS=", 1)[0])


class Yahoo(BaseSearchEngine[TextResult]):
    """Yahoo search engine."""

    name = "yahoo"
    category = "text"
    provider = "bing"

    search_url = "https://search.yahoo.com/search"
    search_method = "GET"

    items_xpath = "//div[contains(@class, 'relsrch')]"
    elements_xpath: ClassVar[Mapping[str, str]] = {
        "title": ".//div[contains(@class, 'Title')]//h3//text()",
        "href": ".//div[contains(@class, 'Title')]//a/@href",
        "body": ".//div[contains(@class, 'Text')]//text()",
    }

    def build_payload(
        self,
        query: str,
        region: str,
        safesearch: str,
        timelimit: str | None,
        page: int = 1,
        **kwargs: str,  # noqa: ARG002
    ) -> dict[str, Any]:
        """Build a payload for the search request."""
        country, _, language = region.lower().partition("-")
        subdomain = _SUBDOMAINS.get(country, country if country in _COUNTRIES else "")
        origin = f"https://{subdomain}.search.yahoo.com" if subdomain else "https://search.yahoo.com"
        if language not in _LANGUAGES:
            language = "zh_chs" if language == "zh" else "any"
        vm = {"on": "r", "moderate": "i", "off": "p"}.get(safesearch.lower(), "i")
        preferences = f"v=1&vm={vm}&fl=1&vl=lang_{language}&pn=10&rw=new&userset=1"
        self.http_client.client.set_cookies(origin, {"sB": preferences})
        self.search_url = f"{origin}/search;_ylt={token_urlsafe(24 * 3 // 4)};_ylu={token_urlsafe(47 * 3 // 4)}"
        payload = {"p": query}
        if page > 1:
            payload["b"] = f"{(page - 1) * 7 + 1}"
        if timelimit:
            payload["btf"] = timelimit
        return payload

    def post_extract_results(self, results: list[TextResult]) -> list[TextResult]:
        """Post-process search results."""
        post_results = []
        for result in results:
            if result.href.startswith("https://www.bing.com/aclick?"):
                continue
            if "/RU=" in result.href:
                result.href = extract_url(result.href)
            post_results.append(result)
        return post_results
