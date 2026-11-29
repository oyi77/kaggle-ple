# ple-plan-verify-v1 — PLE harness submission (Stage 1 entry kit)

Harness for the Kaggle submission of Physical-Engineering's Last Exam
(PLE; google-research/ple, Apache-2.0), a benchmark of real engineering work
over structural / civil / electrical / mechanical tasks, graded 0–1 per task by
programmatic checks and/or an LLM rubric judge. Competition: https://www.kaggle.com/competitions/physical-engineerings-last-exam

This is a Stage 1 (writeup + gate) entry: harness + submission metadata, ready
for the 4-command minimum-requirement checks, with dev-set `artifacts/`
generation still pending (gate below). Orthogonal notes on inputs are flagged
HONEST-GATE.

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
Claude cache marking kept; prompts reworked for physical-engineering failure
modes, inner-monologue and fresh-context verification wording for 3.8-style
models. `taskbridge.py` implements the serve WebSocket protocol; `requirements.txt`
pins `openai` + `websockets`.

## Submission metadata

- `submission.yaml`: `model_api: google-cloud/claude-opus-5-5` (target for
  Stage 2's 11-model sponsored set; registry current at fetch time — verify
  `uv run python -m kit models` against the live kit before submitting).
- The evaluator injects `MODEL_*` / `OPENAI_*` / `ANTHROPIC_*` variables; the
  entry holds no keys. (Local experiments on a personal key are blessed by the
  kit rules; the committed `model_api` must match what the entry calls.)
- Required repo root items: `submission.yaml` ✓, `serve.py` ✓, license ✓
  (MIT), unpacked `artifacts/` (pending, see below).

Build/install/serve:
```
uv venv --python 3.12 /opt/harness/venv
uv pip install --python /opt/harness/venv/bin/python -r requirements.txt
# serve: /opt/harness/venv/bin/python serve.py on $PORT (as in submission.yaml)
```

Local validation from the kit root:
```
uv run python -m kit validate ../kaggle-ple   # submission.yaml only, no Docker
uv run python -m kit check ../kaggle-ple       # Docker + a local model proxy; ends "ready to submit" only when artifact checks pass too
```

## HONEST-GATE: status against kit check

- `submission.yaml` fields and file rules: only `validate` ran clean.
- `kit check` full runs (build/listen/smoke/model/egress/artifacts) and
  `eval/run.py` dev-set execution could not run in this environment yet:
  1. Blocked by host tooling: Harbor 0.20.0 not preinstalled (install path
     exists: `uv tool install harbor==0.20.0 --with websockets`,
     piped into `~/.local/bin` by uv), and *local* dev scoring needs a model
     path — a Vertex/local-proxy setup for `google-cloud/<id>`, or a
     documented personal-API model (openai/anthropic/gemini/openai-compatible)
     for local runs only.
- **artifacts/ not generated; none hand-written.** `artifacts/` must be
  exported by `eval/run.py` or `kit artifacts --from`, from a harness run on
  the declared model; hand-made or hand-edited folders are refused/zeroed by the
  kit rules and reproduce the competition's fair-play guarantees ("no
  hard-coding, no reading graders, no self-artifacts at runtime").
- Gating item for whoever picks this up: the Hugging Face dev dataset
  `google/physical-engineerings-last-exam` is gated (accept terms + HF token
  with access); then `uv run python eval/run.py ../kaggle-ple --env-file
  local.env` (judge: JUDGE_BASE_URL/API_KEY default to the submission's own
  model for local runs; the leaderboard judge is Claude Opus 5.5).

No task artifacts, scores, or prize claims are made here; stage-2 entries then
run 56 hidden tasks × 3 attempts on the performance-cost Pareto with a 0.138
mean-score prize bar, and stage 1 is a qualification gate only.

## Status tags for upstream readers

- `name` in submission.yaml: `ple-plan-verify-v1` (leaderboard entry naming rules: 2–39 chars of a–z/0–9/-).
- All harness-adjacent files are LF, untracked `*.env`/keys stay out (`.gitignore`); no LFS, no symlinks.
- Fair play: no hard-coded task answers, no reading of graders/artifacts at
  runtime, no provider-hosted tools (egress-blockable), no web search.
