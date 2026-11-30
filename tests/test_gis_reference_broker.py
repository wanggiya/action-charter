"""The reference gate tests use in-memory transports and synthetic credentials."""
from hashlib import sha256
import json

import httpx

from scripts.gis_reference_broker import ReferenceBroker


def body(text, *, model="reference", tokens=128):
    return json.dumps({
        "model": model, "max_tokens": tokens, "stream": False,
        "messages": [{"role": "user", "content": text}],
    }).encode()


def test_reference_gate_rejects_unreviewed_scope_and_stops_at_call_limit():
    reviewed = body("Inspect the synthetic GIS fixture")
    second = body("Review the recorded synthetic result")
    wrong_model = body("Inspect fixture", model="other")
    too_many_tokens = body("Inspect fixture", tokens=1025)
    captured = []

    def upstream(request):
        captured.append(request)
        return httpx.Response(503)

    broker = ReferenceBroker(
        model="reference",
        reviewed={sha256(item).hexdigest() for item in (reviewed, second, wrong_model, too_many_tokens)},
        gate_key="test-local", upstream_key="test-provider",
        upstream=httpx.MockTransport(upstream), max_calls=1, max_bytes=512,
    )
    with httpx.Client(transport=httpx.MockTransport(broker.handle), base_url="http://127.0.0.1") as client:
        def request(payload, key="test-local", path="/v1/chat/completions"):
            return client.post(path, content=payload, headers={"Authorization": f"Bearer {key}"})

        assert request(reviewed, key="wrong").status_code == 401
        assert request(reviewed, path="/other").status_code == 404
        assert request(b"x" * 513).status_code == 413
        assert request(wrong_model).status_code == 400
        assert request(too_many_tokens).status_code == 400
        assert request(body("UNREVIEWED_PRIVATE_MARKER")).status_code == 403
        assert not captured
        assert request(reviewed).status_code == 503
        assert request(reviewed).status_code == 429
        assert request(second).status_code == 429

    assert len(captured) == 1
    assert captured[0].content == reviewed
    assert captured[0].headers["Authorization"] == "Bearer test-provider"
