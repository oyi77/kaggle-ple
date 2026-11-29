# ple-plan-verify-v1 — PLE harness submission (Stage 1 entry kit)

Harness for the Kaggle submission of Physical-Engineering's Last Exam
(PLE; google-research/ple, Apache-2.0), a benchmark of real engineering work
over structural / civil / electrical / mechanical tasks, graded 0–1 per task by
programmatic checks and/or an LLM rubric judge. Competition: https://www.kaggle.com/competitions/physical-engineerings-last-exam

Stage 1 (writeup + gate) entry: harness + submission metadata, ready for the
4-command minimum-requirement checks. Dev-set `artifacts/` are NOT present:
the honest gate (HF gated dataset + no model endpoint) is documented below.
No artifacts were fabricated; no money or score is claimed.

## Harness

Three-role loop per task, `serve.py`:

1. **Planner** — read-only inspection of the task container; writes a plan:
   each deliverable with its exact path and format, method, and checks.
2. **Worker** — executes the plan with the model's tool loop (bash / read /
   write in the task container); domain prompts push source-verified numbers
   (drawing callouts, code-table rows, unit consistency, no early stop).
3. **Verifier** — fresh conversation, worker's summary + plan; recomputes key
   numbers from deliverables, hunts misread callouts / wrong clauses / unit
   slips / incomplete scope, sends gaps back for up to 2 fix rounds.

Adapted from `sample_submissions/plan-verify` in google-research/ple (Apache-2.0):
role split, wrap-up/deadline handling, context-overflow cutoff, retry recovery,
and Claude cache marking kept; prompts reworked for physical-engineering failure
modes (quote the source before using any number, keep units end to end, verify
the final artifact at its final path, never stop early). `taskbridge.py`
implements the serve WebSocket protocol; `requirements.txt` pins `openai` +
`websockets`.

## Submission metadata

- `submission.yaml`: `name: ple-plan-verify-v1`, `model_api:
  google-cloud/claude-opus-5-5` (target; current 11-model sponsored set verified
  via `uv run python -m kit models`).
- The evaluator injects `MODEL_*` / `OPENAI_*` / `ANTHROPIC_*` variables; the
  entry holds no keys. Local experiments on a personal key are blessed by the
  kit rules; the committed `model_api` must match what the entry calls.
- Required repo root items: `submission.yaml` ✓, `serve.py` ✓, license ✓ (MIT,
  `LICENSE`), unpacked `artifacts/` — NOT present, see gate below.

## HONEST-GATE: status against kit check (run 2026-11-29)

- `uv run python -m kit validate /home/openclaw/kaggle-ple` → `ok:
  ple-plan-verify-v1, google-cloud/claude-opus-5-5 (Claude Opus 5.5); egress
  none`, exit 0 (kit root /tmp/ple-kit, cloned from github.com/google-research/ple).
- `uv run python -m kit models` → 11 models incl. `google-cloud/claude-opus-5-5`.
- `python3 -m py_compile serve.py taskbridge.py writeup/generate_figures.py` → exit 0.
- `uv run python -m kit artifacts /home/openclaw/kaggle-ple` → `REFUSED  no
  artifacts/ folder: run 'uv run python eval/run.py <your entry>', which writes
  it, then commit it` (expected: no dev run).
- Harbor `uv tool install harbor==0.20.0 --with websockets` → installed;
  `harbor --version` → 0.20.0.
- **`uv run python eval/run.py` and full `kit check` (build/listen/smoke/model/
  egress/artifacts) were NOT run.** Two hard blockers:
  1. Dev set lives in gated HF dataset `google/physical-engineerings-last-exam`
     (revision b3857a3f…, 29 tasks). Local token authenticates but file download
     returns `GatedRepoError 403`; dataset terms not accepted by that account.
     Kaggle `competitions download physical-engineerings-last-exam` → `403
     Forbidden`; competition files list shows only `NOTE.md`.
  2. No usable model endpoint on this host: kit's `google-cloud/<id>` path needs
     Vertex AI proxy (`gcloud` not installed, no `VERTEXAI_PROJECT`); the
     exported `ANTHROPIC_API_KEY` returns `401 invalid x-api-key`; no OpenAI or
     Gemini key present.
- Per kit fair-play rules, `artifacts/` must be exported by `eval/run.py` from
  the submitted harness and declared model; none were hand-created. The
  `kit check` "ready to submit" string is NOT claimable until a real run.
- **Kaggle submit path:** Writeups tab
  https://www.kaggle.com/competitions/physical-engineerings-last-exam/writeups
  requires hackathon join / login; nothing was submitted, no receipt exists.

## Writeup

`writeup/WRITEUP.md` (≤2,000 words, 5 rubric criteria, 3 figures):
`fig1_architecture.png` (real architecture from harness source),
`fig2_budget_design.png` (designed time split from serve.py constants — not a
measured cost curve), `fig3_failure_taxonomy.png` (taxonomy template with
counts at zero pending a real dev run). Generator: `writeup/generate_figures.py`
(needs graphviz `dot` + matplotlib). No scores or ablations are fabricated;
sections mark what is instrumented vs pending.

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

## Status tags for upstream readers

- `name` in submission.yaml: `ple-plan-verify-v1` (2–39 chars a–z/0–9/-).
- Harness-adjacent files are LF; `*.env`/keys stay out (`.gitignore`); no LFS,
  no symlinks.
- Fair play: no hard-coded task answers, no reading of graders/artifacts at
  runtime, no provider-hosted tools (egress-blockable), no web search.