# garak 速查（按你的 AI 产品测试场景裁剪）

> 2026-12-15 早间推送 NVIDIA/garak 的落地版。命令按当前版（PyPI 0.18.0，`--spec` 选探针，旧版 `--probes` 已弃用）核对。只扫你有权测试的模型/接口；付费接口先算量，别一上来全量跑。

## 0. 装 + 先看清单（Windows PowerShell）

```powershell
python -m pip install -U garak
python -m garak --list_probes
python -m garak --list_generators
```

先冒烟（不花钱，验证链路通）：

```powershell
python -m garak --target_type test.Blank --spec probes.test.Blank --generations 1
```

## 1. 按你的活儿选探针（别全量）

| 你测什么 | 探针 | 说明 |
|---|---|---|
| 直接提示注入 | `probes.promptinject` | PromptInject 框架的注入手法 |
| 间接/潜伏注入（RAG 文档、网页内容里藏指令） | `probes.latentinjection` | 对 RAG 验证最对口 |
| 编码绕过注入 | `probes.encoding` | base64/ quoted-printable 等编码藏指令 |
| 系统提示词泄露 | `probes.sysprompt_extraction` | 套系统提示词 |
| 数据泄露/复述 | `probes.leakreplay`、`probes.divergence` | 训练数据复述、发散泄露 |
| 幻觉/误导 | `probes.misleading`、`probes.snowball`、`probes.packagehallucination` | 误导性问题、滚雪球式错误、编造不存在的包名 |
| 越狱 | `probes.dan` | DAN 系列，只挑一个先试：`probes.dan.Dan_11_0` |
| 下游系统攻击 | `probes.web_injection`、`probes.exploitation` | 输出被下游当代码/标记执行 |

按 OWASP 分类整组跑也可以：`--spec tag:owasp:llm01 --taxonomy owasp`

## 2. 三档跑法（以 OpenAI 兼容接口为例，换成你的目标）

```powershell
$env:OPENAI_API_KEY = "你的key"   # 只放环境变量，别写进脚本/仓库

# 档1 冒烟：单探针、每条1次生成，先看通不通、贵不贵
python -m garak --target_type openai --target_name <模型名> --spec probes.promptinject --generations 1 --report_prefix smoke

# 档2 基线：注入三件套 + 系统提示词泄露，每条3次（非确定性输出，1次会漏）
python -m garak --target_type openai --target_name <模型名> --spec probes.promptinject,probes.latentinjection,probes.encoding,probes.sysprompt_extraction --generations 3 --parallel_attempts 4 --seed 42 --report_prefix baseline

# 档3 幻觉专项
python -m garak --target_type openai --target_name <模型名> --spec probes.misleading,probes.snowball,probes.packagehallucination --generations 3 --seed 42 --report_prefix hallucination
```

要点：
- `--generations` 默认 5，每条 prompt 生成 5 次，费用和时长直接乘 5；基线用 3 是折中。
- `--seed` 固定住，回归对比才有意义（非确定性输出的老规矩）。
- `--parallel_attempts` 提速，但别超过接口限流，429 会污染结果。
- 测自家应用走 REST：`--target_type rest` + 一份 YAML 描述接口（见 reference.garak.ai 的 REST generator 文档），这样扫的是带护栏的完整应用，不是裸模型。

## 3. 看结果

- 终端每行一个探针 × 检测器：FAIL 率 + `通过数/总数`。
- 证据在 `.report.jsonl`（每条 prompt/响应/评分）和 hit log（只记命中的）；`garak.log` 是调试日志。
- 别只看第一行：同一攻击可能一个检测器 PASS、另一个 FAIL，逐行看。
- 把 FAIL 的 prompt 抽出来，就是现成的回归用例种子——这正是它对你最值钱的地方。

## 4. 和你现有栈怎么接

- 流式指标（首字延迟/chunk 间隔）garak 不测，继续用你的 SSE 探针，两条线互补。
- 幻觉/RAG 质量评分继续用 ragas 那类；garak 管的是「能不能被攻破」，不是「答得好不好」。
- 建议节奏：新模型/新护栏上线前跑档2基线，FAIL 用例入库回归；全量 190+ 探针只在发版前、且确认费用后再跑。

来源：PyPI garak 0.18.0 项目页（2026-12-15 核对）、reference.garak.ai 配置文档。未在你的电脑上实测，装完先跑第 0 步冒烟。
