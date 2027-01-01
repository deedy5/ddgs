import pytest

from ddgs.utils import _normalize_text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("first\nsecond", "first second"),
        ("first\r\n\r\nsecond", "first second"),
        ("first\tsecond", "first second"),
        ("first&#10;second", "first second"),
        ("zero\u200bwidth", "zerowidth"),
        ("first \u200b second", "first second"),
    ],
)
def test_normalize_text_whitespace_and_control_chars(raw: str, expected: str) -> None:
    assert _normalize_text(raw) == expected
