# WireMock AI Fault-Injection Stubs

An OpenAI-compatible `POST /v1/chat/completions` endpoint that fails on demand. Switch scenarios by changing the request's `model` name — no client code changes beyond pointing `base_url` at WireMock.

| model | Simulates | Verifies |
|---|---|---|
| `mock-ok` | Normal 200 reply | Baseline path |
| `mock-slow` | 8-second fixed delay | First-token timeout handling |
| `mock-stream` | SSE dribbled in 7 chunks over 3.5s | Streaming parser, gap tolerance |
| `mock-429` | 429 + `Retry-After: 5` | Backoff honoring Retry-After |
| `mock-500` | 500 error body | Error UX and retry policy |
| `mock-badjson` | 200 with truncated JSON | Parse-failure fallback |
| `mock-empty` | Empty response, connection closed | Connection error handling |
| `mock-reset` | Connection reset | Same as above |
| `mock-flaky` | 503 first, then 200 | Retry logic (reset via `POST /__admin/scenarios/reset`) |

## Run

```bash
docker run --rm -p 8080:8080 -v "$PWD:/home/wiremock" wiremock/wiremock
pip install pytest requests
pytest -v test_wiremock_ai_faults.py
```

Stub fields follow WireMock's official fault-simulation docs (`fixedDelayMilliseconds`, `chunkedDribbleDelay`, `fault`, scenarios). Chinese notes: `README-zh.md`.
