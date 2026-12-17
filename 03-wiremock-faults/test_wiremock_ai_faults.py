# WireMock AI 接口故障注入冒烟测试
# 前置：先按 README 把 WireMock 跑起来（默认 http://localhost:8080）
# 运行：pytest -v test_wiremock_ai_faults.py
import os
import time

import pytest
import requests

BASE = os.environ.get("WIREMOCK_BASE", "http://localhost:8080")
URL = f"{BASE}/v1/chat/completions"


def chat(model, timeout=10):
    # 用 model 名切换场景，请求体保持 OpenAI 兼容格式
    return requests.post(
        URL,
        json={"model": model, "messages": [{"role": "user", "content": "hi"}]},
        timeout=timeout,
    )


def test_ok():
    r = chat("mock-ok")
    assert r.status_code == 200
    assert r.json()["choices"][0]["message"]["content"]


def test_rate_limit_429():
    r = chat("mock-429")
    assert r.status_code == 429
    assert r.headers.get("Retry-After") == "5"


def test_server_error_500():
    assert chat("mock-500").status_code == 500


def test_malformed_json():
    # 状态码 200 但 body 是截断的 JSON，客户端解析应报错而不是崩溃
    r = chat("mock-badjson")
    assert r.status_code == 200
    with pytest.raises(ValueError):
        r.json()


def test_slow_first_token_timeout():
    # 服务端固定延迟 8 秒，客户端 2 秒超时应先触发
    start = time.time()
    with pytest.raises(requests.Timeout):
        chat("mock-slow", timeout=2)
    assert time.time() - start < 5


def test_flaky_retry_then_ok():
    # 先复位场景，再验证：第一次 503，第二次 200
    requests.post(f"{BASE}/__admin/scenarios/reset", timeout=5)
    assert chat("mock-flaky").status_code == 503
    assert chat("mock-flaky").status_code == 200
