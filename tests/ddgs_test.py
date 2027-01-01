import time

import pytest

from ddgs import DDGS
from ddgs.base import BaseSearchEngine
from ddgs.results import TextResult


@pytest.fixture(autouse=True)
def pause_between_tests() -> None:
    time.sleep(2)


def test_context_manager() -> None:
    with DDGS() as ddgs:
        results = ddgs.text("python")
        assert len(results) > 0


def test_text_search() -> None:
    results = DDGS().text("wolf")
    assert isinstance(results, list)
    assert len(results) > 0


@pytest.mark.parametrize(
    ("backend", "page", "expected"),
    [
        ("auto", 1, {"wikipedia", "grokipedia"}),
        ("auto", 2, {"other"}),
        ("wikipedia, duckduckgo", 2, {"other"}),
        ("wikipedia, grokipedia", 2, {"wikipedia", "grokipedia"}),
    ],
)
def test_text_search_encyclopedias_by_page(
    monkeypatch: pytest.MonkeyPatch, backend: str, page: int, expected: set[str]
) -> None:
    def fake_search(self: BaseSearchEngine[TextResult], query: str, **kwargs: object) -> list[TextResult]:
        source = self.name if self.name in {"wikipedia", "grokipedia"} else "other"
        return [TextResult(title=query, href=f"https://{self.name}.test/{i}", body=source) for i in range(2)]

    monkeypatch.setattr(BaseSearchEngine, "search", fake_search)
    results = DDGS().text("paris", backend=backend, page=page, max_results=4)
    assert {r["body"] for r in results} == expected


def test_images_search() -> None:
    results = DDGS().images("tiger")
    assert isinstance(results, list)
    assert len(results) > 0


def test_news_search() -> None:
    results = DDGS().news("rabbit")
    assert isinstance(results, list)
    assert len(results) > 0


def test_videos_search() -> None:
    results = DDGS().videos("monkey")
    assert isinstance(results, list)
    assert len(results) > 0


#def test_books_search() -> None:
#    results = DDGS().books("mouse")
#    assert isinstance(results, list)
#    assert len(results) > 0


def test_extract() -> None:
    result = DDGS().extract("https://httpbin.org/html")
    assert isinstance(result, dict)
    assert "url" in result
    assert "content" in result
    assert isinstance(result["content"], str)
    assert len(result["content"]) > 0


def test_extract_text_plain() -> None:
    result = DDGS().extract("https://httpbin.org/html", fmt="text_plain")
    assert isinstance(result["content"], str)
    assert len(result["content"]) > 0


def test_extract_content() -> None:
    result = DDGS().extract("https://httpbin.org/html", fmt="content")
    assert isinstance(result["content"], bytes)
    assert len(result["content"]) > 0
