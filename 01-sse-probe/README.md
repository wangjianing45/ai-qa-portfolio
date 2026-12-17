# SSE Streaming Probe

mitmproxy addon that measures streaming (Server-Sent Events) AI responses from the client's point of view:

- **Time-to-first-token** — request start to first chunk
- **Chunk count and bytes**
- **Maximum inter-chunk gap** — where the UI appears to freeze
- **Total duration**

It installs a tap on `flow.response.stream`, so chunks are timed as they actually arrive rather than after mitmproxy buffers the full response.

## Usage

```bash
mitmdump -s sse_probe.py --set sse_host=api.example.com
```

Point the client device/app proxy at this machine (port 8080) and install the mitmproxy CA certificate (mitm.it), the same setup as Charles. Leave `sse_host` empty to measure every `text/event-stream` response.

Example output:

```
[SSE] api.example.com/v1/chat/completions 首字=0.842s chunk数=57 最大间隔=1.203s 总时长=6.415s 字节=8231
```
