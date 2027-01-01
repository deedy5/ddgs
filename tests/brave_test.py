from unittest.mock import patch

import pytest

from ddgs.engines.brave import Brave


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("on", "strict"),
        ("ON", "strict"),
        ("On", "strict"),
        ("moderate", None),
        ("Moderate", None),
        ("off", "off"),
        ("OFF", "off"),
    ],
)
def test_brave_safesearch_cookie(mode: str, expected: str | None) -> None:
    with patch("ddgs.base.HttpClient") as client:
        Brave().build_payload("Paris", "us-en", mode, None)
    cookies = client.return_value.client.set_cookies.call_args.args[1]
    if expected is None:
        assert "safesearch" not in cookies
    else:
        assert cookies["safesearch"] == expected
