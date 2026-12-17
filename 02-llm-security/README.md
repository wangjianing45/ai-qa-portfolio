# LLM Security Test Playbook (garak)

Probe selection and run tiers for testing LLM applications with NVIDIA/garak, trimmed to the risks that matter in production AI features:

| Risk | Probe family |
|---|---|
| Direct prompt injection | `probes.promptinject` |
| Latent injection via RAG documents / web content | `probes.latentinjection` |
| Encoding bypasses (base64 etc.) | `probes.encoding` |
| System-prompt extraction | `probes.sysprompt_extraction` |
| Hallucination / misleading answers | `probes.misleading`, `probes.snowball`, `probes.packagehallucination` |
| Jailbreaks | `probes.dan` |

Three run tiers — smoke (1 generation, cost check), baseline (injection trio + prompt extraction, 3 generations, fixed seed), hallucination-focused — with explicit cost controls (`--generations` defaults to 5 and multiplies API spend). Failing prompts from `.report.jsonl` become regression-case seeds, so a one-off scan turns into a repeatable regression suite.

Full commands and notes: `garak-cheatsheet.md` (Chinese).
