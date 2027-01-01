import subprocess
import sys
from pathlib import Path


def _run_in_fresh_process(code: str) -> None:
    # Other tests load the real class, so the lazy proxy is only exercised in a new interpreter.
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_proxy_setattr_reaches_real_class() -> None:
    _run_in_fresh_process("""
from ddgs import DDGS
DDGS.threads = 1
from ddgs.ddgs import DDGS as RealDDGS
assert RealDDGS is not DDGS
assert RealDDGS.threads == 1
assert DDGS.threads == 1
""")


def test_proxy_delattr_reaches_real_class() -> None:
    _run_in_fresh_process("""
from unittest.mock import patch
from ddgs import DDGS
from ddgs.ddgs import DDGS as RealDDGS
assert RealDDGS is not DDGS
DDGS.custom = 1
del DDGS.custom
assert not hasattr(RealDDGS, "custom")
with patch.object(DDGS, "threads", 1):  # uses delattr to undo the patch
    assert RealDDGS.threads == 1
assert RealDDGS.threads is None
""")
