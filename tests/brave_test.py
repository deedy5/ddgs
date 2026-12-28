from types import SimpleNamespace

import pytest

from ddgs import DDGS
from ddgs.http_client import HttpClient


@pytest.mark.parametrize(("region", "country"), [("fr-fr", "fr"), ("uk-en", "gb"), ("wt-wt", "all")])
def test_brave_replaces_country_cookie(monkeypatch: pytest.MonkeyPatch, region: str, country: str) -> None:
    cookies = []

    def request(http: HttpClient, _method: str, url: str, **_kwargs: object) -> SimpleNamespace:
        cookies.append(http.client.get_cookies(url))
        html = '<div data-type="web"><a href="https://example.com"><div class="title">News</div></a></div>'
        return SimpleNamespace(status_code=200, text=html)

    monkeypatch.setattr(HttpClient, "request", request)
    ddgs = DDGS()
    ddgs.text("local news", backend="brave", region="us-en")
    ddgs.text("local news", backend="brave", region=region)

    assert cookies == [{"country": "us", "useLocation": "0"}, {"country": country, "useLocation": "0"}]
