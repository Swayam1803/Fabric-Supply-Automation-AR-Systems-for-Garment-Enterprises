"""Tiny static file server with SPA fallback for frontend/.

`python -m http.server` 404s on client-side routes like /login or /tryon on
a hard refresh, since no such file exists on disk. This subclass serves
index.html for any path that isn't a real file, so the client router
(src/ui/router.js) gets a chance to render the route. Stdlib only -- no new
dependency, replaces `python -m http.server`.

Run from anywhere: `python frontend/serve.py [port]` (default port 5500).
"""
import http.server
import sys
from pathlib import Path

DIRECTORY = Path(__file__).resolve().parent


class SpaFallbackHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIRECTORY), **kwargs)

    def translate_path(self, path: str) -> str:
        real_path = super().translate_path(path)
        if not Path(real_path).is_file():
            return super().translate_path("/index.html")
        return real_path


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5500
    # Explicit IPv4 bind -- http.server.test()'s default (bind=None) can pick
    # an IPv6-only socket on some setups, which then refuses IPv4 127.0.0.1
    # connections even though the port shows as listening.
    http.server.test(HandlerClass=SpaFallbackHandler, port=port, bind="127.0.0.1")


if __name__ == "__main__":
    main()
