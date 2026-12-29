import time
from urllib.parse import quote

import pytest

from ddgs import DDGS
from ddgs.engines.duckduckgo import Duckduckgo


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


def test_duckduckgo_redirect_query_parameters() -> None:
    engine = Duckduckgo()
    target = "https://example.org/search?q=red%20fox&page=2"
    page = f"""
    <div class="body"><a href="//duckduckgo.com/l/?uddg={quote(target, safe='')}&amp;rut=abc">Wrapped</a></div>
    <div class="body"><a href="https://example.org/search?q=red%20fox&amp;page=2">Direct</a></div>
    """
    results = engine.post_extract_results(engine.extract_results(page))
    assert [result.href for result in results] == ["https://example.org/search?q=red+fox&page=2"] * 2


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
