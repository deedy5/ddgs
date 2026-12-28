from unittest.mock import patch

import pytest

from ddgs.engines.brave import Brave


@pytest.mark.parametrize(
    ("timelimit", "expected"),
    [("2025-01-01..2025-01-31", "2025-01-01to2025-01-31"), ("d", "pd"), ("w", "pw"), ("m", "pm"), ("y", "py")],
)
def test_brave_timelimit(timelimit: str, expected: str) -> None:
    engine = Brave()
    with patch.object(engine, "request", return_value=None) as request:
        engine.search("macOS release notes", timelimit=timelimit)
    request.assert_called_once_with(
        "GET", engine.search_url, params={"q": "macOS release notes", "source": "web", "tf": expected}
    )


@pytest.mark.parametrize(
    "timelimit",
    ["hour", "2025-02-29..2025-03-01", "2025-01-01..2025-01-32", "20250101..20250131", "2025-01-31..2025-01-01"],
)
def test_brave_invalid_timelimit(timelimit: str) -> None:
    with pytest.raises(ValueError, match="Invalid Brave timelimit"):
        Brave().build_payload("python", "us-en", "moderate", timelimit)


@pytest.mark.parametrize("timelimit", ["", None])
def test_brave_without_timelimit(timelimit: str | None) -> None:
    engine = Brave()
    with patch.object(engine, "request", return_value=None) as request:
        engine.search("python", timelimit=timelimit)
    request.assert_called_once_with("GET", engine.search_url, params={"q": "python", "source": "web"})
