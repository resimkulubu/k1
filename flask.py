from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Optional
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server


@dataclass
class Request:
    method: str
    form: Dict[str, str]
    args: Dict[str, str]


class RequestProxy:
    def __init__(self) -> None:
        self._request: Optional[Request] = None

    def _set(self, request: Request) -> None:
        self._request = request

    def __getattr__(self, name: str) -> Any:
        if self._request is None:
            raise AttributeError("Request is not available outside a request context")
        return getattr(self._request, name)


request = RequestProxy()


class Flask:
    def __init__(self, name: str) -> None:
        self.name = name
        self._routes: Dict[tuple[str, str], Callable[[], str]] = {}

    def route(self, path: str, methods: Optional[Iterable[str]] = None) -> Callable[[Callable[[], str]], Callable[[], str]]:
        methods = list(methods or ["GET"])

        def decorator(func: Callable[[], str]) -> Callable[[], str]:
            for method in methods:
                self._routes[(path, method.upper())] = func
            return func

        return decorator

    def __call__(self, environ: Dict[str, Any], start_response: Callable[..., Any]) -> list[bytes]:
        path = environ.get("PATH_INFO", "/")
        method = environ.get("REQUEST_METHOD", "GET").upper()
        query_data = parse_qs(environ.get("QUERY_STRING", ""))
        args = {key: values[0] for key, values in query_data.items() if values}
        form: Dict[str, str] = {}
        if method == "POST":
            length = int(environ.get("CONTENT_LENGTH") or 0)
            raw_body = environ.get("wsgi.input").read(length).decode("utf-8")
            parsed = parse_qs(raw_body)
            form = {key: values[0] for key, values in parsed.items() if values}
        request._set(Request(method=method, form=form, args=args))
        handler = self._routes.get((path, method))
        if handler is None:
            start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
            return [b"Not Found"]
        response_body = handler()
        start_response("200 OK", [("Content-Type", "text/html; charset=utf-8")])
        return [response_body.encode("utf-8")]

    def run(self, host: str = "127.0.0.1", port: int = 5000, debug: bool = False) -> None:
        server = make_server(host, port, self)
        if debug:
            print(f" * Running on http://{host}:{port} (Press CTRL+C to quit)")
        server.serve_forever()
