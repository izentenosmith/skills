---
name: eval-workspace
description: The eval workspace (../skills-workspace) — where every run lives, which iterations still exist, and how evals/benchmark.md is updated from it
type: entity
verified: 2026-12-11
volatility: high
---

# The eval workspace

**What it is.** The only copy of every eval run, its grading files and its baseline. It is outside
git, so it can't be rebuilt from the repo.

**Where it lives.** `skills-workspace/` beside the main checkout, shared by every worktree
(`evals/run.py::default_workspace`), as `iteration-N/eval-<id>-<name>/{with_skill/repK,old_skill}/`.

**How it behaves.** After grading, `run.py` aggregates every `iteration-*` folder into the
workspace's own `benchmark.md`. That is not the committed result. `evals/benchmark.md` follows the
curated list in `evals/README.md` ("`benchmark.md` was aggregated from iterations …"), which leaves
out superseded re-runs.

**Traps.**
- **`iteration-1` to `iteration-36` are gone.** The user deleted them on 2026-11-12 to free disk
  space, on purpose. No recorded row depends on them any more: iteration 49 re-ran evals 0–58, and
  every row now comes from iteration 48 or later, so `aggregate.py --record` over the curated list
  rebuilds the whole benchmark. The list, and how to record from a scratch tree, are in
  [[benchmark-recorded-from-iteration-49]].
- Old iterations may be deleted again. Check which folders exist before any rebuild; if one the list
  needs is gone, replace the re-scored rows by hand instead of recording.
- The workspace is shared by every session in this repo: [[eval-workspace-shared-across-sessions]].

**Sources.** `evals/run.py::main`, `evals/aggregate.py`, `evals/README.md`, user 2026-11-12, commits 636aa21 and 3ea15e9 (records over the list). Absorbed
the notes eval-workspace, benchmark-from-curated-list and eval-iterations-1-36-missing.
