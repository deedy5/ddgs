# ruff: noqa: INP001, S101
"""Test Brave cookies on overlapping requests."""

from concurrent.futures import ThreadPoolExecutor
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Barrier, Event, Thread
from typing import Any
from urllib.parse import parse_qs, urlsplit

from ddgs.engines.brave import Brave


def test_overlapping_brave_cookies() -> None:
    """Each search sends only its own SafeSearch and region cookies."""
    received: dict[str, dict[str, str]] = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            query = parse_qs(urlsplit(self.path).query)["q"][0]
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
            received[query] = {key: value.value for key, value in cookies.items()}
            self.send_response(204)
            self.end_headers()

    strict_ready = Event()
    ready = Barrier(2, timeout=5)

    class OverlappingBrave(Brave):
        def request(self, *args: Any, **kwargs: Any) -> Any:  # noqa: ANN401
            # Finish building both searches before either sends its request.
            if kwargs["params"]["q"] == "school":
                strict_ready.set()
            if kwargs["params"]["q"] != "default":
                ready.wait()
            return super().request(*args, **kwargs)

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        engine = OverlappingBrave(proxy=f"http://127.0.0.1:{server.server_port}", timeout=5)
        engine.search_url = "http://search.brave.com/search"
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                strict = pool.submit(engine.search, "school", region="us-en", safesearch="on")
                assert strict_ready.wait(timeout=5)
                engine.search("research", region="de-de", safesearch="off")
                strict.result()
            engine.search("default", region="fr-fr")
        finally:
            server.shutdown()
            thread.join()

    assert received == {
        "school": {"us": "us", "useLocation": "0", "safesearch": "strict"},
        "research": {"de": "de", "useLocation": "0", "safesearch": "off"},
        "default": {"fr": "fr", "useLocation": "0"},
    }
