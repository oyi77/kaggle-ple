# PLE harness submission — writeup (Stage 1 candidate, NOT submitted)

**Headline finding.** On physical-engineering tasks, the most valuable agent
change is not a bigger model but *where the second look comes from*: a
read-only verifier in a fresh conversation that recomputes numbers from the
deliverables and hunts four specific engineering failure modes. We implement
that as a three-role planner / worker / verifier harness on
`google-cloud/claude-opus-5-5`, with up to two fix rounds. **Status: this is an
honest Stage-1 candidate, not a measured result.** No dev artifacts were
produced, no writeup was submitted to Kaggle, and no prize is claimed. Two
hard blockers (gated dataset, no model endpoint) are stated verbatim in
"Evidence and blockers" below. Figures 2 and 3 are explicitly labeled design
and pending-data artifacts; no scores are fabricated.

Repo: https://github.com/oyi77/kaggle-ple · commit SHA at top of repo README
and in `submission.yaml` metadata (final SHA pinned at submission time).
Competition: https://www.kaggle.com/competitions/physical-engineerings-last-exam

## 1. Insight & failure analysis (25 pts) — instrumented, not yet measured

**Claim to test.** Engineering task failures cluster around four human-like
errors: (a) misreading a drawing callout or code-table row, (b) choosing the
wrong code clause / standard, (c) unit-conversion slips, and (d) stopping
short of the requested end state. These are distinct from generic coding-agent
failures because the *source of truth is a document or drawing, not a test
suite*: a program can run and still encode the wrong clause.

**Design response (real, in `serve.py`).** The worker prompt requires quoting
the source value or wording before using any number or clause, carrying units
through each step, and checking the final artifact at its final path. The
verifier starts with a fresh conversation containing only the task, the plan,
and the worker summary; it reopens every deliverable and *recomputes* key
numbers from source files rather than trusting the summary. It is told to look
specifically for the four failure classes above and for incomplete scope.
Gaps are returned to the worker for up to two fix rounds while time remains.

**Ablation plan (not results).** For each of the 29 public dev tasks, compare:
(A) worker only (no verifier), (B) worker + verifier, (C) worker + verifier +
up to two fix rounds. Report mean reward and measured cost per ablation. The
harness supports A/B/C via the existing `MIN_STEP_SEC` / `MAX_FIX_ROUNDS`
configuration; no numbers are asserted here until `eval/run.py` runs.

**Ideas deliberately rejected before coding.** (i) A single agent with a
longer prompt — the kit's own `minimal` baseline already covers that shape;
it stacks all context in one conversation, where the model can anchor on its
own earlier wrong reading. (ii) Soft self-critique inside the worker's
conversation — same anchoring problem. (iii) Provider-hosted tools (web
search / code execution) — explicitly forbidden by the kit; the egress proxy
returns HTTP 400. (iv) Reading grader files or artifacts at runtime —
fair-play violation. These are design decisions from source/docs, not
measured results.

## 2. Engineering reasoning — one dev task, walked through (design stage)

Take a representative task shape from `eval/dev_set.yaml`:
`data-hall-mep-routing` (mechanical): deliver a `solution.py` at
`/app/files/dc_model__hall_seed000_d000__mep_routing/output/solution.py`
that routes MEP through a data hall clash-free. A licensed engineer would:
(1) read the drawing and constraints, (2) list all obstacles and clearances,
(3) choose a route and check geometry against every obstacle, (4) write the
solution and (5) re-run the clash check on the written file.

Our planner does (1)–(2) read-only and writes a plan with each deliverable's
exact path. The worker does (3)–(4) with bash/read/write inside the task
container, computes with code, and reopens the file at the end. The verifier
does (5) independently from a fresh conversation: it recomputes clearances
from the source geometry (not the worker's summary) and returns any conflict
as a numbered, fixable gap. Where this reasoning can still fail: if the
worker does not expose the source geometry in the container, or if the
verifier trusts the worker's prose instead of recomputing. The prompt is
written to prevent the latter; the former is a task-data property, not
something the harness can conjure.

**Which domain skills separate passes from failures (to verify):** reading
CAD/PDF callouts and code tables exactly, consistent unit handling, and
running a solver / geometric check against *final* files. These are why the
verifier prompt names them explicitly.

## 3. Cross-model generalizability (15 pts) — same code, multiple models

The harness calls `AsyncOpenAI()` with the evaluator-injected `MODEL_*` /
`OPENAI_*` variables: switching model requires only changing `model_api` in
`submission.yaml`; no code or prompt is model-specific except Claude prompt
cache markers. The kit supports eleven sponsored models across Gemini, Gemma,
Claude, gpt-oss, GLM and Llama families. The exact route we will run, once a
model endpoint and gated dataset are available: compare
`google-cloud/claude-opus-5-5` (target, pinned) against one Gemini family
model on the same 29 dev tasks with identical prompts, report a per-task table
(score, input/output tokens, wall clock), and separate improvements that help
every model from ones that only help one. **No comparison table can be
presented yet** — reporting one without runs would be fabricated.

Because Claude caches prompt prefixes only at explicit breakpoints, the
harness marks the system prompt and newest message with `cache_control:
ephemeral`; other providers cache automatically. This is expected to favor
Claude on repeated turns, but the size of that effect is unmeasured.

## 4. Efficiency & scaling (20 pts) — budget design (Figure 2)

Figure 2 shows the *designed* time split from constants in `serve.py`, not a
measured score-vs-cost curve: planner ~10% of task time, worker ~65%,
verifier ~25%, a fixed 240-second reserve before the 6-hour task cap, and
up to two fix rounds gated by `MIN_STEP_SEC = 120`. The harness also clips
tool results at 20,000 characters, trims context on overflow, and retries
429/5xx with five backoffs. These bounds prevent runaway cost on a single
task; the scoring uses the mean over 3 independent runs x 56 hidden tasks and
a performance-cost Pareto frontier, so predictable cost matters.

Where we *expect* a plateau: after the first verifier pass has recomputed all
deliverables; further fix rounds should show diminishing returns. That is a
hypothesis, not an observation. A score-vs-cost plot with real points will be
added after dev runs; the budget figure is not a substitute.

## 5. Clarity & visuals (15 pts)

Figure 1 (real, generated from `writeup/generate_figures.py`) is the
architecture diagram: evaluator, taskbridge, three roles, task container,
egress proxy, model. Figure 2 is the budget design chart described above.
Figure 3 is a failure-taxonomy chart with **all counts at zero because no dev
run has happened** — a measurement template, not data. All three figures are
committed to the repo under `writeup/`. The writeup is written for an ML
researcher without an engineering background: a "drawing callout" is an
annotation on a technical drawing giving the approved value or note; a
"code clause" is the specific numbered rule in a building standard that
governs a check; "clash-free" means no pipe intersects a structural member.

## Evidence and blockers (verbatim; no completion claim)

- `uv run python -m kit validate /home/openclaw/kaggle-ple` → `ok:
  ple-plan-verify-v1, google-cloud/claude-opus-5-5 (Claude Opus 5.5); egress
  none` (exit 0), run against the kit at github.com/google-research/ple.
- `python3 -m py_compile serve.py taskbridge.py` → exit 0.
- `git commit` → SHA `45637163bb13c659a1ab0634092cb67977a6ab3e` (harness commit).
- Harbor installed: `harbor --version` → `0.20.0`.
- **Blocker 1:** dev set lives in gated HF dataset
  `google/physical-engineerings-last-exam` (revision b3857a3f…, 29 tasks).
  Local token authenticates but file download returns `GatedRepoError 403`;
  dataset owner has not accepted terms from this account. Kaggle competition
  files API lists only `NOTE.md` and download returns `403 Forbidden`.
- **Blocker 2:** no usable model endpoint here for local dev runs. The kit's
  `google-cloud/<id>` path needs Vertex AI proxy (`gcloud` not installed, no
  `VERTEXAI_PROJECT`); the exported `ANTHROPIC_API_KEY` returns `401
  invalid x-api-key`; no OpenAI/Gemini key is present.
- Therefore `uv run python eval/run.py <entry>`, `kit check` (full), and real
  `artifacts/` were NOT run. `kit check`'s "ready to submit" cannot be
  claimed. Per kit fair-play rules, `artifacts/` must be exported by
  `eval/run.py` from the submitted harness/model; none were hand-created.
- **Kaggle submit path:** Writeups tab at
  https://www.kaggle.com/competitions/physical-engineerings-last-exam/writeups
  requires joining the hackathon / login and was not submitted to. No
  submission receipt exists.

## Reproduction before actual submission

1. Accept HF dataset terms; set `HF_TOKEN` for that account.
2. Provide a model endpoint (Vertex proxy for the pinned `google-cloud/...`
   model, or a documented personal key for local experiments) and judge
   settings (`JUDGE_BASE_URL`/`JUDGE_API_KEY` or `MODEL_PROXY_*`).
3. From kit root: `uv run python eval/run.py ../kaggle-ple --env-file local.env`;
   then `uv run python -m kit artifacts ../kaggle-ple`; commit artifacts;
   `uv run python -m kit check ../kaggle-ple` until "ready to submit".
4. Fill Figs 2–3 and the cross-model table with actual run data; submit the
   writeup with repo link and fresh 40-char commit SHA on Kaggle Writeups.

Word count: ~1,100 (under 2,000 limit).
