#!/usr/bin/env python3
"""Generates the Stage-1 writeup figures for ple-plan-verify-v1.

Fig1: real harness architecture (graphviz `dot`).
Fig2: time-budget design from constants in serve.py (NOT a measured cost curve).
Fig3: failure taxonomy, counts zero until a real dev run exists. No fabrication.

Run: python3 writeup/generate_figures.py  (needs graphviz `dot` + matplotlib)
"""
import pathlib
import re
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).parent
SERVE = (HERE.parent / "serve.py").read_text()

DOT = r'''
digraph PLE {
  rankdir=LR; node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11];
  edge [fontname="Helvetica", fontsize=9];
  subgraph cluster_task { label="task container (task files, no net)"; style=dashed; color="#888";
    T [label="task msgs: files, workdir,\nlimits, task MCP servers", fillcolor="#E8F0FE"];
  }
  subgraph cluster_serve { label="serve container (harness)"; style=dashed; color="#888";
    E [label="evaluator\n(WebSocket serve protocol v1)", fillcolor="#E8F0FE"];
    TBD [label="taskbridge: exec / read / write / http / logs", fillcolor="#FFF3E0"];
    S [label="serve.py solve()\nplanner + worker + verifier\n+ at most 2 fix rounds", fillcolor="#E8F0FE"];
    PL [label="planner (read-only)"];
    W [label="worker (edit)"];
    V [label="verifier (read-only)"];
    P [label="openai AsyncOpenAI client", fillcolor="#E6F2E6"];
  }
  CL [label="egress proxy: only model API host;\nhosted tools / web blocked", fillcolor="#FDE7E9"];
  M [label="model: google-cloud/claude-opus-5-5", fillcolor="lightyellow"];
  E -> TBD [label="requests"]; TBD -> T [label="container ops", style=dotted];
  S -> PL [label="step"]; PL -> W [label="plan"]; W -> V [label="summary"];
  V -> W [label="gaps"]; S -> P; P -> CL [label="HTTPS"]; CL -> M;
}
'''

dotfile = HERE / "fig1_architecture.dot"
dotfile.write_text(DOT)
subprocess.run(
    ["dot", "-Tpng", "-Gdpi=140", "-o", str(HERE / "fig1_architecture.png"),
     str(dotfile)], check=True,
)

wrap_up = int(re.search(r"WRAP_UP_SEC = (\d+)", SERVE).group(1))
plan_share = float(re.search(r"PLAN_SHARE = ([\d.]+)", SERVE).group(1))
check_share = float(re.search(r"CHECK_SHARE = ([\d.]+)", SERVE).group(1))

fig, ax = plt.subplots(figsize=(9.2, 3.6), dpi=140)
labels = [f"plan ~{plan_share * 100:.0f}%", f"work ~{(1 - plan_share - check_share) * 100:.0f}%",
          f"check ~{check_share * 100:.0f}%", f"reserve {wrap_up}s before 6h cap"]
# Validated default categorical palette slots 1, 2, 3, 8. Orange/aqua
# require the visible legend and direct segment labels used below.
colors = ["#257de0", "#f47230", "#00b894", "#ec4647"]
left = 0.0
for i, share in enumerate([plan_share, 1 - plan_share - check_share, check_share]):
    ax.barh([0], [share * 100], left=left, color=colors[i], edgecolor="white",
            height=0.5, label=labels[i])
    left += share * 100
ax.barh([0], [wrap_up / 21600 * 100], left=100 - wrap_up / 21600 * 100,
        color=colors[3], edgecolor="white", height=0.5, hatch="//", label=labels[3])
ax.set_xlim(0, 100)
ax.set_yticks([])
ax.set_xlabel("share of per-task wall-clock budget (%) - design split, not measured score/cost")
ax.set_title("Fig 2. Compute-budget design (constants in serve.py; no dev scores measured - see writeup blocker)", fontsize=9)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.42), ncol=2, fontsize=7, frameon=False)
fig.tight_layout()
fig.savefig(HERE / "fig2_budget_design.png", bbox_inches="tight")
plt.close(fig)

cats = ["misread drawing / callout or table row", "picked wrong code clause / standard",
        "unit or conversion error", "stopped short of the task's end state",
        "tool / format / protocol error", "other / not yet classified"]
fig, ax = plt.subplots(figsize=(9.2, 3.4), dpi=140)
ax.barh(cats, [0] * len(cats), color="#4C78A8", height=0.5)
ax.set_xlim(0, 1)
ax.set_xlabel("dev-set failure count (29 public dev tasks)")
ax.set_title("Fig 3. Dev-set failure taxonomy - counts pending first real run (NONE fabricated)", fontsize=9)
ax.text(0.5, 0.02,
        "blocked: gated HF dataset google/physical-engineerings-last-exam + no model endpoint",
        transform=ax.transAxes, ha="center", fontsize=7.5, color="#B22222")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(HERE / "fig3_failure_taxonomy.png", bbox_inches="tight")
plt.close(fig)

print("wrote fig1_architecture.png, fig2_budget_design.png, fig3_failure_taxonomy.png")
