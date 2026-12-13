# STICHTAG: evidence-bound ad budget allocation

STICHTAG decides where the next ad dollars go. It uses only the evidence available at each request's cutoff, and it shows the records behind every number. A deterministic rules engine computes every amount and metric. A tool-using language-model agent makes only the judgments the rules cannot: whether a creative meets a placement rule, whether a claim in the question holds, and what the request asks for. The writer turns the plan into text: it writes slots, and code renders every number from the engine. Auditors check every row before output.csv is written.

## Setup
- **Python 3.10 or newer:** `pip install -r code/requirements.txt`. The runtime needs only `pydantic`; `pytest` and `pyflakes` are for the tests.
- **ffmpeg and ffprobe** on PATH, to read video frames.
- **One model provider:**
  - **OpenRouter** (used for the submitted run): set `OPENROUTER_API_KEY` in the environment. It is read from there only and never written anywhere.
  - **Local Ollama:** `ollama pull qwen3:8b` and `ollama pull qwen2.5vl:7b`, with the server at `http://localhost:11434`.
- **Layout.** Extract `code.zip` into the repository's `code/` folder, with the kickoff `dataset/` at the repository root:
  ```
  <repository>/
  ├── dataset/       the kickoff inputs
  └── code/          the contents of code.zip: README.md, main.py, requirements.txt, stichtag/, evaluation/, traces/, docs/, ...
  ```
- **Run from the repository root.** Every command below (`python code/main.py`, `python code/evaluation/main.py`, `python -m pytest code/tests -q`) works unchanged from there. `docs/CLAIMS.md` is read at runtime, at the repository root or at `code/docs/` (where the zip puts it).

## Reproduce output.csv
One command from the repository root writes `output.csv` there:
```
python code/main.py
```
It runs `code/run_all.py`, then the final audit (`code/refine.py --audit-only`).
- **Resuming.** It checkpoints after every case, so a rerun resumes. A clean run starts without the checkpoint `code/runs/full_rows.jsonl`.
- **The final check.** output.csv is written only when all 500 rows pass the invariants, the schema and the output contract.
- **The critic.** `--refine` adds the critic proof on samples and gold, then up to 2 critic rounds on flagged cases. It is **off by default**: measured on the 500, its net decision change was zero. It fixed one infrastructure fallback and turned case_409 wrong by objecting to conditions outside the creative rule (docs/DECISIONS.md D84–D85).
- `--dry-run` replays everything from the cache only, counts the calls that are not cached, and projects their cost.

### Configuration of the submitted run
```
STICHTAG_PROVIDER=openrouter  STICHTAG_COMPLIANCE_POLICY=text=model,metadata=model,vision=model  STICHTAG_WRITER=llm
python code/main.py --workers 6
```
- **The provider default.** When `OPENROUTER_API_KEY` is set, `main.py` defaults to OpenRouter.
- **All switches:**
  - `STICHTAG_PROVIDER`: `ollama` | `openrouter`
  - `STICHTAG_TEXT_MODEL` / `STICHTAG_VISION_MODEL`: default `anthropic/claude-haiku-5.5` on OpenRouter
  - `STICHTAG_AGENT`: `on` | `off`
  - `STICHTAG_VISION_MODE`: `questions` | `describe` | `off`
  - `STICHTAG_WRITER`: `llm` | `template`
  - `STICHTAG_COMPLIANCE_POLICY`: model or rules per compliance group
  - `STICHTAG_SPEND_LIMIT_USD`: default 4.70
  - `STICHTAG_CACHE_ONLY=1`: replay only, never call a server

## Evaluate a run
```
python code/evaluation/main.py
```
- **`code/evaluation/evaluation.md`:** one verdict per scored case, with its evidence, reasoning and decision checks and its trace steps, from `output.csv` and `code/traces/`.
- **`code/evaluation/usage_report.md`:** calls, tokens and cost per provider and model.
- **Tests:** `python -m pytest code/tests -q` (offline; no model is called).

## Results of the submitted run
| measure | result |
|---|---|
| official samples (37), allocations and unallocated, agent path | 37/37 (gate measurement, 2026-12-13 10:45) |
| hand-derived blind gold (50), agent path | 49/50 (rules path 46/50). Correct-to-wrong against the rules path: case_75, a borderline label kept as is (D77) |
| compliance agreement with the development labels: text / metadata / vision | 22/22 / 4/4 / **37/40** with the vision escalation (32/40 without; 0 ads approved that a label rejects; D89) |
| writer verifier pass after one retry (37 samples) | 34/37 (91.9%) |
| spec agreement with the regex extractor (500 requests) | fields 98.4% on the first answer and 99.8% after one re-ask; requests with every field agreeing 76.6% and 96.4% |
| full run (the submission) | 500 cases, 500 agent-led, 0 fallbacks; 35 rows with template text; evaluator 500 PASS (risk: 40 HIGH, 331 MEDIUM, 129 LOW); final audit 0 of 500 rows failing any of 7 checks |
| cost of the run (OpenRouter usage.cost) | $0.0129 for the 20 calls answered in this run ($0.000026 per request); 4,484 of 4,504 calls replayed earlier paid calls. A cold run without the cache is $1.340 ($0.0027 per request). |
| wall time | 24 s for the full run (6 workers, warm cache); about 12 minutes cold |

## Architecture
```
request → ledger (records visible at the cutoff only) → agent (tool calls)
        → engine plan + invariants + compliance gate → writer (slots rendered by code)
        → row checks → output.csv → final audit
```

### Entry points (`code/`)
| file | role |
|---|---|
| `main.py` | the one command: full run, then the final audit (`--refine` adds the critic proof and rounds; `--dry-run` projects cost) |
| `run_all.py` | full run: parallel workers, checkpoint and resume, traces, row checks, contract check, writes output.csv |
| `refine.py` | auditor and critic rounds (`--refine`), critic proof (`--proof`), final audit (`--audit-only`) |
| `evaluation/main.py` | evaluator: one verdict per case (evidence, reasoning, decision, trace steps) and the usage report |

### Development measurements (`code/`)
| file | role |
|---|---|
| `eval_agent.py`, `eval_writer.py`, `eval_compliance.py`, `eval_spec.py` | gate measurements: agent, writer, compliance and spec |
| `score_samples.py` | rules path against the samples, hand-derived gold and independent gold |
| `check_invariants.py`, `rules_report.py`, `compare_baseline.py` | invariants on all requests, the rules-only run, and the diff against the frozen baseline |

### `code/stichtag/core/`: deterministic
| file | role |
|---|---|
| `ledger.py` | loads the dataset and seals each request's ledger at its cutoff |
| `engine.py` | metrics, statuses, limit checks, A/B arm pooling, qualification, allocation, test cost and timing |
| `pipeline.py` | one request to one row: engine plan, comparisons, evidence |
| `invariants.py` | independent row checks, recomputing metrics from the row's own cited records |
| `output.py` | CSV writing and the output-contract check |
| `counters.py` | per-stage outcome counters |

### `code/stichtag/agent/`: model-driven judgments
| file | role |
|---|---|
| `llm.py` | Ollama or OpenRouter: content-hash cache, per-thread deadline, reasoning per role, cut-off replies retried, never parsed |
| `openrouter.py` | message conversion, Anthropic-only routing, retry and backoff (including transient 402), cost ledger, spend and key stops |
| `agent.py` | tool-calling loop (8 calls, 3 plan attempts, 240 s); fallback never funds an unchecked creative |
| `tools.py` | JSON tool surface over a ledger; compliance gate and invariants behind propose_allocation |
| `spec.py`, `spec_llm.py` | regex request spec and grounded LLM spec, compared field by field |
| `claims.py` | claim detector (from docs/CLAIMS.md) and claim check |
| `manifest.py` | compliance manifest built at runtime per template rule |
| `compliance.py` | identification, metadata conditions in code, vision questions, a second opinion when nothing is approved, and a vision escalation (dense frames, full stills, describe-then-judge) when still nothing is approved |
| `vision_qa.py` | yes/no questions per served frame with vote aggregation; catalog conditions in code |
| `critic.py` | critic agent: grounded objections; settles disagreeing compliance judgments |
| `parallel.py` | ordered thread map, the workers option, running cost line |
| `prompts/*.md` | 11 prompts, each with role, task, outputs, evidence, missing information, refusal conditions and an injection guard |

### `code/stichtag/quality/`: text and checks
| file | role |
|---|---|
| `facts.py` | per-case fact sheet from tool results only |
| `slots.py` | slot table and rendering: the writer types no number |
| `writer.py` | writer with verifier, one retry, deterministic template fallback |
| `auditor.py` | seven-check results audit |

### Support
| path | role |
|---|---|
| `tests/` | offline tests (80) |
| `tools_dev/` | development tools: raw views, rounding search, gold comparison, policy by group, packaging, scheduled chains, finalize (superseded) |
| `gold/` | development reference labels and hand derivations, used only to measure the agent. No runtime code reads them, which the test `tests/test_agent.py::test_dev_labels_are_never_read_at_runtime` proves (no file in `stichtag/` names `gold/` or any file in it) |
| `gold/frames/` | 3 sample frames, not in the repository. They are regenerated from the official dataset by `tools_dev/frame_check.py` (needs ffmpeg), and no test or runtime file reads them |
| `baselines/` | frozen rules baseline and dataset hashes, for development diffs only; no runtime file reads them (`tests/test_refine.py::test_no_runtime_file_reads_baselines`) |
| `traces/` | one JSONL trace per scored case of the submitted run |
| `docs/` | decisions D1–D92, claim catalog (read at runtime), error analysis, benchmarks, derivations, audits |

## How the agent uses completed comparisons
- **Arms from records.** For an A/B test the engine rebuilds each arm from its own deliveries. Refill deliveries and ineligible scopes are never pooled into an arm.
- **Per arm.** It computes the primary and secondary metric and the limit check, and records whether only one element changed. Quoted caption text is ignored when counting changes.
- **When results can be credited.** Only a single-change, settled comparison can be credited to its edit. Otherwise the claim is treated as unproven and a clean test is proposed.
- **Proposed tests.** The cost of a proposed test (arms × price plus fees) is compared with the money left after the rollout. Its result date is compared with the request's deadline. Both are engine values.
- **Claims.** Claims in the question are checked against these records. A contradicted claim can never drive a funded pair.

## How the evaluator reviews decisions
- **Evidence.** Cited records exist, are dated by the cutoff, and belong to eligible scopes.
- **Reasoning.** Metrics are recomputed from the row's own cited records (independently of the engine), statuses are consistent, claims were checked, the text passed the verifier, and test cost and timing are checked where the request gives them.
- **Decision.** The budget reconciles, and caps, limits, peer-ad exclusion and pending or failing secondary metrics are respected.
- **Verdicts.** Each verdict lists the trace steps that produced the plan. FAIL if a hard check fails, REVIEW for a fallback, PASS otherwise.
- **Risk levels.** Each verdict carries a risk level: HIGH for vision-gated decisions and split vision votes; MEDIUM for template-writer rows, unverifiable or contradicted claims, and proposed tests with fit flags; LOW otherwise. The report opens with a summary table and the known limitations, case_75 among them.
- **The auditor's extra checks.** The auditor (`refine.py --audit-only`) adds:
  - every decision difference from the rules-path plan, computed live with the engine (no frozen file is read at runtime), must be explained by a recorded judgment;
  - cross-case consistency;
  - compliance and claims must be traced.

## Cost
- **The submitted run:** $0.0129 of new calls, from OpenRouter's own `usage.cost` per call (see `evaluation/usage_report.md`). Every call priced once, without the cache, it costs $1.340, or $0.0027 per request.
- **All development and measurement:** the OpenRouter account showed $4.32 of $5.00 used (credits endpoint, 14:45). That includes the gate measurements, earlier development runs and a stopped Sonnet vision measurement.
- **Spend stop.** A call that could take the ledger past `STICHTAG_SPEND_LIMIT_USD` is refused.

## Nondeterminism and reproducibility
- **Cache.** Every model call is cached by a SHA-256 of its full request, in `code/.cache/llm/`, which is not shipped. A rerun with the cache replays the same answers, and `STICHTAG_CACHE_ONLY=1` refuses any uncached call.
  - In the submitted run, 4,484 of 4,504 calls were replays of calls paid for during earlier development runs with identical requests; 20 were new.
- **Settings.** Temperature is 0. OpenRouter routing is pinned to the Anthropic provider with fallbacks off, and the serving provider is recorded per call. Reasoning is off, except for compliance judgments (low effort).
- **Cold reruns can differ.** Without the cache, about 6% of compliance judgments differ between cold runs (62/66 identical in a measured repeat).
- **What never varies.** Amounts and metrics never vary: they come from the deterministic engine. The checks on every row (invariants, schema, contract) are deterministic too.
- **History.** A one-time fix to the shared spend ledger was made mid-way through an earlier run on 2026-12-13 (D79): two processes collided on it on Windows. The submitted run is one clean run of `main.py` and was not affected.
- **Rounding.** Float `round(x, 2)`, as the official samples show. No text in the dataset decides otherwise (D22, D62).
