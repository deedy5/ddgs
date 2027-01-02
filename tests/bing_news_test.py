import pytest

from ddgs.engines.bing_news import BingNews


@pytest.mark.parametrize(
    ("page", "expected_first"),
    [
        (1, "1"),
        (2, "11"),
        (3, "21"),
    ],
)
def test_bing_news_payload_first_offset(page: int, expected_first: str) -> None:
    payload = BingNews().build_payload("space exploration", "us-en", "off", None, page=page)
    assert payload["first"] == expected_first
