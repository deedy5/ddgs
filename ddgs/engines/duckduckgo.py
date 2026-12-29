"""Duckduckgo search engine implementation."""

from collections.abc import Mapping
from typing import Any, ClassVar
from urllib.parse import unquote

from lxml import html

from ddgs.base import BaseSearchEngine
from ddgs.results import TextResult


class Duckduckgo(BaseSearchEngine[TextResult]):
    """Duckduckgo search engine."""

    name = "duckduckgo"
    category = "text"
    provider = "bing"

    search_url = "https://html.duckduckgo.com/html/"
    search_method = "GET"

    items_xpath = "//div[contains(@class, 'body')]"
    elements_xpath: ClassVar[Mapping[str, str]] = {"title": ".//h2//text()", "href": "./a/@href", "body": "./a//text()"}

    def build_payload(
        self,
        query: str,
        region: str,
        safesearch: str,  # noqa: ARG002
        timelimit: str | None,
        page: int = 1,
        **kwargs: str,  # noqa: ARG002
    ) -> dict[str, Any]:
        """Build a payload for the search request."""
        payload = {"q": query, "b": "", "l": region}
        if page > 1:
            payload["s"] = f"{10 + (page - 2) * 15}"
        if timelimit:
            payload["df"] = timelimit
        return payload

    def extract_tree(self, html_text: str) -> html.Element:
        """Isolate the encoded destination before TextResult normalizes its query separators."""
        tree = super().extract_tree(html_text)
        prefix = "//duckduckgo.com/l/?uddg="
        for link in tree.xpath("//a[starts-with(@href, $prefix)]", prefix=prefix):
            destination = link.attrib["href"].removeprefix(prefix).partition("&")[0]
            link.attrib["href"] = unquote(destination)
        return tree

    def post_extract_results(self, results: list[TextResult]) -> list[TextResult]:
        """Post-process search results."""
        post_results = []
        for result in results:
            if result.href.startswith("https://duckduckgo.com/y.js?"):
                continue
            post_results.append(result)
        return post_results
