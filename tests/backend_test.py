import logging

import pytest

from ddgs import DDGS
from ddgs.exceptions import DDGSException


def test_explicit_unknown_backend_raises() -> None:
    """An explicitly requested backend that does not exist or is disabled must raise, not fall back to "auto"."""
    http = DDGS()
    with pytest.raises(DDGSException, match="bing - backends do not exist or are disabled"):
        http._get_engines("text", "bing")


def test_search_with_unknown_backend_raises() -> None:
    """The public search methods surface the error for an unknown explicit backend."""
    with pytest.raises(DDGSException, match="Available"):
        DDGS().text("python", backend="bing", max_results=1)


def test_mixed_backends_keep_valid_engines(caplog: pytest.LogCaptureFixture) -> None:
    """A mix of valid and unknown engines keeps the valid ones and warns about the unknown ones."""
    with caplog.at_level(logging.WARNING, logger="ddgs.ddgs"):
        engines = DDGS()._get_engines("text", "brave,nonexistent")
    assert "brave" in [engine.name for engine in engines]
    assert "nonexistent" in caplog.text


def test_auto_backend_returns_all_engines() -> None:
    """The default "auto" backend is untouched and still resolves every enabled engine."""
    engines = DDGS()._get_engines("text", "auto")
    assert "brave" in [engine.name for engine in engines]
