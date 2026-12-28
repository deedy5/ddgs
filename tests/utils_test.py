import pytest

from ddgs.results import TextResult
from ddgs.utils import _normalize_text


@pytest.mark.parametrize(
    "text",
    [
        "Requires Python <3.12 and >=3.10",
        "if a < b and c > d",
    ],
)
def test_normalize_text_keeps_comparisons(text: str) -> None:
    assert _normalize_text(text) == text
    assert TextResult(title=text, body=text).body == text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("<b>bold</b> text", "bold text"),
        ('see <a href="https://example.com">this</a><br/>', "see this"),
        ("<h2>Python</h2>", "Python"),
        ("before<!-- <b>hidden</b> --> after", "before after"),
        ("<b>x</b> &lt; 3 and y &gt; 1", "x < 3 and y > 1"),
    ],
)
def test_normalize_text_strips_html(raw: str, expected: str) -> None:
    assert _normalize_text(raw) == expected
