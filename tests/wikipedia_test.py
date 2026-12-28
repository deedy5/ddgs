import time

import pytest

from ddgs.engines.wikipedia import Wikipedia


@pytest.fixture(autouse=True)
def pause_between_tests() -> None:
    time.sleep(2)


def test_summary_uses_result_edition() -> None:
    engine = Wikipedia()
    engine.build_payload("Paris", "us-en", "moderate", None)
    html = engine.request("GET", engine.search_url)

    # A French search starts before the English response is processed.
    engine.build_payload("Paris", "fr-fr", "moderate", None)
    results = engine.extract_results(html)

    assert results[0].href.startswith("https://en.wikipedia.org/")
    assert "is the capital" in results[0].body
