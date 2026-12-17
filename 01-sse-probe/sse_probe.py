# mitmproxy 流式输出探针：测首字延迟、chunk 间隔、总时长
# 用法：mitmdump -s sse_probe.py --set sse_host=api.example.com
# 手机/客户端代理指向本机 8080，证书装法同 Charles 那套（mitm.it 下载）
import time
from mitmproxy import ctx, http

class SSEProbe:
    def load(self, loader):
        # 只测指定域名，留空则测所有 text/event-stream 响应
        loader.add_option("sse_host", str, "", "只统计该域名")

    def request(self, flow: http.HTTPFlow):
        flow.metadata["t0"] = time.perf_counter()

    def responseheaders(self, flow: http.HTTPFlow):
        ctype = flow.response.headers.get("content-type", "")
        host = ctx.options.sse_host
        if "text/event-stream" not in ctype:
            return
        if host and host not in flow.request.pretty_host:
            return
        # 开流式转发，否则 mitmproxy 会等全量响应才放行，测不出真实间隔
        stats = {"chunks": 0, "bytes": 0, "first": None, "last": None, "max_gap": 0.0}
        flow.metadata["sse"] = stats

        def tap(chunks):
            for chunk in chunks:
                now = time.perf_counter()
                if stats["first"] is None:
                    stats["first"] = now
                elif stats["last"] is not None:
                    stats["max_gap"] = max(stats["max_gap"], now - stats["last"])
                stats["last"] = now
                stats["chunks"] += 1
                stats["bytes"] += len(chunk)
                yield chunk

        flow.response.stream = tap

    def response(self, flow: http.HTTPFlow):
        s = flow.metadata.get("sse")
        if not s or s["first"] is None:
            return
        t0 = flow.metadata["t0"]
        ctx.log.info(
            f"[SSE] {flow.request.pretty_host}{flow.request.path[:60]} "
            f"首字={s['first']-t0:.3f}s chunk数={s['chunks']} "
            f"最大间隔={s['max_gap']:.3f}s 总时长={s['last']-t0:.3f}s 字节={s['bytes']}"
        )

addons = [SSEProbe()]
