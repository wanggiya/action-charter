"""Offline request gate for reviewed GIS reference payloads.

The caller supplies a fake upstream transport. This module opens no sockets and
does not resolve provider credentials or configure a live endpoint.
"""
from collections.abc import Callable
from hashlib import sha256
import json
from secrets import compare_digest
from threading import Lock

import httpx


class ReferenceBroker:
    """Accept reviewed bodies within the limits for one offline run."""

    def __init__(
        self, *, model: str, reviewed: set[str], gate_key: str,
        upstream: httpx.MockTransport, upstream_key: str,
        max_calls: int = 62, max_tokens: int = 1024, max_bytes: int = 128_000,
        review_fixture_request: Callable[[bytes], bool] | None = None,
    ):
        if not model or (not reviewed and review_fixture_request is None) or not gate_key or not upstream_key:
            raise ValueError("Model, reviewed payloads and separate keys are required")
        if not isinstance(upstream, httpx.MockTransport) or gate_key == upstream_key:
            raise ValueError("The offline broker requires a fake upstream and distinct keys")
        if not (0 < max_calls <= 62 and 0 < max_tokens <= 1024 and 0 < max_bytes <= 128_000):
            raise ValueError("Invalid reference limits")
        self.model = model
        self.reviewed = frozenset(reviewed)
        self.max_calls = max_calls
        self.max_tokens = max_tokens
        self.max_bytes = max_bytes
        self._gate_key = gate_key
        self._upstream_key = upstream_key
        self._upstream = upstream
        self._lock = Lock()
        self._review_fixture_request = review_fixture_request
        self._used = set()

    def handle(self, request: httpx.Request) -> httpx.Response:
        if request.method != "POST" or request.url.path != "/v1/chat/completions" or request.url.query:
            return httpx.Response(404)
        expected = ("Bearer " + self._gate_key).encode()
        if not compare_digest(request.headers.get("Authorization", "").encode(), expected):
            return httpx.Response(401)

        body = request.content
        if not 0 < len(body) <= self.max_bytes:
            return httpx.Response(413)
        try:
            payload = json.loads(body)
        except (ValueError, UnicodeError):
            return httpx.Response(400)
        if not isinstance(payload, dict) or payload.get("model") != self.model:
            return httpx.Response(400)
        tokens = payload.get("max_tokens")
        if type(tokens) is not int or not 0 < tokens <= self.max_tokens or payload.get("stream") is not False:
            return httpx.Response(400)

        digest = sha256(body).hexdigest()
        with self._lock:
            if len(self._used) >= self.max_calls or digest in self._used:
                return httpx.Response(429)
            if digest not in self.reviewed and (
                self._review_fixture_request is None or not self._review_fixture_request(body)
            ):
                return httpx.Response(403)
            self._used.add(digest)

        # A failed upstream attempt still consumes the reviewed request.
        return self._upstream.handle_request(httpx.Request(
            "POST", "https://reference.invalid/v1/chat/completions", content=body,
            headers={"Authorization": "Bearer " + self._upstream_key,
                     "Content-Type": "application/json"},
        ))
