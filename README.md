# AI QA Portfolio — Jianing Wang

Software QA engineer with 3 years of experience across a mobile game and web platform (Bilibili), AI features in an enterprise collaboration product (Alibaba DingTalk), an industrial B2B platform, and a connected-car mobile app. Focused on LLM-powered features: streaming-output metrics, hallucination and prompt-injection testing, RAG verification, and regression strategies for nondeterministic outputs.

This repository collects three small, runnable pieces of that toolkit. Each one targets a failure mode that generic functional testing misses.

## 1. SSE streaming probe (`01-sse-probe/`)

A mitmproxy addon that measures what users actually feel in a streaming AI response: time-to-first-token, chunk count, maximum inter-chunk gap, total duration, and bytes transferred. It taps the response stream (`flow.response.stream`) so measurements reflect real chunk timing instead of buffered delivery.

Run: `mitmdump -s sse_probe.py --set sse_host=api.example.com`

## 2. LLM security test playbook (`02-llm-security/`)

A garak-based probe selection and run plan for LLM applications: direct and latent (RAG/document-borne) prompt injection, encoding bypasses, system-prompt extraction, and hallucination probes, in three tiers (smoke / baseline / hallucination-focused) with fixed seeds and generation counts chosen to control API cost. Failing prompts are extracted as regression-case seeds.

## 3. WireMock fault-injection stubs (`03-wiremock-faults/`)

Ten WireMock stubs that emulate an OpenAI-compatible `POST /v1/chat/completions` endpoint under failure: 8-second first-token delay, SSE chunk dribble, 429 with `Retry-After`, 500s, truncated JSON, empty response, connection reset, and a flaky 503-then-200 sequence for retry verification. Switch scenarios by changing the request's `model` name; point the client's `base_url` at WireMock and run the included pytest smoke suite.

## What a client gets

Reproducible reports: exact prompts, payloads, timings, severity, and suggested fixes — not "the AI answered wrong" notes. Happy to start with a small paid trial: a focused audit of one AI feature with a written report.

---

# AI 测试作品集（中文说明）

3 年软件测试经验：手游与 Web 平台（哔哩哔哩）、企业协作产品 AI 功能（阿里钉钉）、工业 B 端平台、车联网 APP。专注大模型应用质量保障：流式输出指标、幻觉与提示词注入测试、RAG 核验、非确定性输出的回归策略。

- `01-sse-probe/`：mitmproxy 流式探针，测首字延迟、chunk 数、最大间隔、总时长。
- `02-llm-security/`：garak 探针选型与三档跑法（注入 / 泄露 / 幻觉），FAIL 用例抽成回归种子。
- `03-wiremock-faults/`：WireMock 故障注入桩，模拟超时、429、截断 JSON、连接重置等异常，附 pytest 冒烟。

交付物是可复现的缺陷报告和可运行的脚本，可先小单试跑。
