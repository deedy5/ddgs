from datetime import datetime, timezone
from unittest.mock import patch

import pytest

from ddgs.engines.mojeek import Mojeek


@pytest.mark.parametrize(
    ("timelimit", "expected"),
    [
        (None, "python release"),
        ("d", "python release since:20261226"),
        ("w", "python release since:20261220"),
        ("m", "python release since:20261127"),
        ("y", "python release since:20251227"),
        ("2026-01-01..2026-02-01", "python release"),
    ],
)
def test_mojeek_timelimit(timelimit: str | None, expected: str) -> None:
    engine = Mojeek()
    with patch("ddgs.engines.mojeek.datetime") as clock, patch.object(engine, "request", return_value="") as request:
        clock.now.return_value = datetime(2026, 12, 27, tzinfo=timezone.utc)
        engine.search("python release", timelimit=timelimit)

    assert request.call_args.kwargs["params"]["q"] == expected
