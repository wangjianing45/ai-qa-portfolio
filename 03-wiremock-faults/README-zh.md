# WireMock AI 接口故障注入桩

今早推的 wiremock/wiremock 的配套实操包：一套现成的 OpenAI 兼容接口
（`POST /v1/chat/completions`）故障场景桩，靠请求里的 `model` 名切换，
不用改被测代码的地址之外的任何东西——把 base_url 指到 WireMock 即可。

## 怎么跑（二选一）

Docker（推荐，不用装 Java）：

```bash
cd wiremock-ai-faults
docker run --rm -p 8080:8080 -v "$PWD:/home/wiremock" wiremock/wiremock
```

Windows PowerShell 把 `$PWD` 换成 `${PWD}`。

本地 jar（需 Java 11+，jar 从 wiremock.org 下载 standalone 版）：

```bash
java -jar wiremock-standalone.jar --port 8080 --root-dir .
```

起来后冒烟：

```bash
pip install pytest requests
pytest -v test_wiremock_ai_faults.py
```

## 场景表（改 model 名即切换）

| model | 模拟什么 | 验什么 |
|---|---|---|
| `mock-ok` | 正常 200 回复 | 基线通路 |
| `mock-slow` | 固定延迟 8 秒 | 首字超时、客户端 timeout 是否生效 |
| `mock-stream` | SSE 分 7 块、3.5 秒滴完 | 流式解析、chunk 间隔容忍 |
| `mock-429` | 429 + `Retry-After: 5` | 限流退避是否读 Retry-After |
| `mock-500` | 500 错误体 | 错误提示与重试策略 |
| `mock-badjson` | 200 但 JSON 截断 | 解析异常兜底 |
| `mock-empty` | 空响应直接断开 | 连接异常处理 |
| `mock-reset` | 连接重置 | 同上（Windows 上此故障可能表现为挂起而非重置，官方文档注明） |
| `mock-flaky` | 第一次 503、之后 200 | 重试逻辑；复位：`POST /__admin/scenarios/reset` |

## 说明

- 桩文件在 `mappings/`，一个场景一个 JSON，字段按 WireMock 官方
  Simulating Faults 文档（fixedDelayMilliseconds / chunkedDribbleDelay / fault / scenario）。
- 这套包在 Muse 这边只做了 JSON 合法性与 pytest 语法校验，本机没装 Java，
  没真跑过 WireMock；第一次用先跑冒烟测试确认。
