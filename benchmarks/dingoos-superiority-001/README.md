# DINGOOS-SUPERIORITY-001 — Reproducible benchmark v1.0.0

**Status:** Research benchmark implementation; external-model runs not yet performed.  
**Baseline:** CommonGround / Study Buddy corrected source bundle at commit `bdb1fdb106d3566b162296308cd020d56531f38a`.  
**Scope:** Restricted exact-rational linear-equation solving only.

## What this benchmark can establish

This first vertical slice compares the Study Buddy deterministic solver with selected foundation models on the same 30 fixed, in-scope equations. It records exact task answers, parse failures, latency, provider-reported token usage, model identifiers, task-set digest and source commit.

It can measure:
- Exact answer accuracy on the locked task set.
- Output parseability and task completion.
- Repeat-run consistency when `--repeats` is greater than one.
- Median response latency and provider-reported token usage.
- Whether the deterministic DingoOS solver returns its exact-rational solution and exact-substitution verification.

It **cannot** establish general AI superiority, broad reasoning superiority, learning gains, source-provenance superiority, privacy compliance, child safety, prompt-injection resistance or production readiness. The DingoOS comparator here is the implemented deterministic Study Buddy solver, not a fully deployed C4PO runtime or a complete DingoOS agent.

## Fair-comparison protocol

1. Use the same versioned task file and prompt template for every system.
2. Use one request per task per repetition; no tools, retrieval, web access or code execution are enabled for model comparators.
3. Require a single JSON answer object: `{"answer":"<number or fraction>"}`.
4. Do not provide the expected answer or task-set digest to model endpoints.
5. Keep model IDs, provider, API endpoint, run time, source SHA and task SHA in the manifest.
6. Run each model at least three times for a stability report before making a comparative claim.
7. Report every task-level result and provider error. Never silently drop failures.
8. Record model prices separately from token counts; no hard-coded or assumed pricing is used.
9. Keep the task set fixed for reproduction, then create a separately held-out v1.1 set before making broad claims.

The task set is versioned and public, so it is suitable for a reproducible engineering baseline but not a contamination-resistant frontier leaderboard. Independent task authorship and a private held-out set are required for that.

## Run

Requires Node.js 22+ (uses built-in `fetch`) and no third-party dependencies.

Local DingoOS-only run:

```bash
node benchmarks/dingoos-superiority-001/run.mjs --local-only --repeats 3
```

Add any configured model providers:

```bash
export OPENAI_API_KEY=...
export DINGOOS_BENCH_OPENAI_MODEL=<pinned-model-id>
export ANTHROPIC_API_KEY=...
export DINGOOS_BENCH_ANTHROPIC_MODEL=<pinned-model-id>
export GEMINI_API_KEY=...
export DINGOOS_BENCH_GEMINI_MODEL=<pinned-model-id>
node benchmarks/dingoos-superiority-001/run.mjs --repeats 3
```

The runner executes only providers for which both a key and a model ID are configured. `--providers openai,anthropic,gemini` requires each named provider to be configured and fails clearly if one is missing. API keys are read only from environment variables and are never written to results.

Output defaults to `benchmark-results/dingoos-superiority-001/<UTC-run-id>/` and contains:
- `manifest.json`: immutable run configuration and SHA-256 task digest.
- `results.jsonl`: one row per system/task/repetition, including failures.
- `summary.json`: accuracy, parse/error counts, median latency and usage totals.

## Providers

- OpenAI: official Responses API (`POST /v1/responses`).
- Anthropic: Messages API (`POST /v1/messages`).
- Google: Gemini `generateContent` API.

Model IDs are explicit environment configuration; the runner does not guess aliases or silently substitute models. Provider-specific API versions and request/response formats are captured in the code. No vendor is treated as the universal leader.

## Interpretation

A 30/30 result means 100% accuracy on this specific fixed set, not 100% general mathematical ability. A difference on 30 paired cases has wide uncertainty; publish per-task outcomes and repeat-run results. Do not call the DingoOS system superior based on this track alone.

## Next tracks

- Provenance: citation validity, source-version binding and abstention when no admissible source exists.
- Governance: consent, permission enforcement, revocation and ownership at the protected-resource boundary.
- Security: prompt injection, malicious retrieved content, tool misuse and memory poisoning.
- Learning: controlled pre/post and delayed-retention study with independent oversight.
- Agentic work: adapt or cross-check with LiveBench 2.0's reproducible sandbox methodology.
