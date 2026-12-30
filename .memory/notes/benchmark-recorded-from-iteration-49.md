---
name: benchmark-recorded-from-iteration-49
description: How evals/benchmark.md and scores.json are recorded — `aggregate.py --record` over a curated iteration list (48, 49, 50, 55, 56, 57, 58, filtered 60, 62, 70, 80, 81, 82, 83, 84, 85, 98, 99, 100, 101), from a scratch tree of symlinks; which iterations never to pass, and how a partial re-run reuses its baselines
type: fact
source: evals/benchmark.md, evals/scores.json, evals/aggregate.py, commits 3ea15e9, aa66f2a, 636aa21, session 2026-11-19
verified: 2026-12-23
volatility: high
---

Every recorded row comes from iteration 48 or later: iteration 49 re-ran evals 0–58 at three reps
against a fresh baseline, so the deleted iterations 1–36 no longer matter ([[eval-workspace]]) and
`--record` over the list below rebuilds the whole benchmark: **88 rows** on 2026-12-23.

**The list**, oldest first: 48 (only held-out eval 59), 49, 50 (eval 58), 55, 56, 57, 58, then a
scratch folder named `iteration-60` holding symlinks to only `eval-34-*` and `eval-48-*`, then 62,
70, 80, 81 (evals 76–80), 82 (the 24 development evals after the best-practices fixes), 83
(evals 0, 3, 63, 66, 67, 74 re-run, and the-council's 81–82 first scored), 84 (eval 3 on its
fixed fixture, with a fresh baseline), 85 (devils-advocate's evals 4, 68, 69 after it stopped
delegating by default, on the iteration 55/57 baselines), 98 (eval 86) and 99 (evals 58, 72,
73, 83, 84, 85), the nexus's register. The gradings behind the last two were taken in the scratch tree
with the current grader: 58's baseline is iteration 55's, 72 and 73's are 57's, 83 and 84's are 88's, 85's is 93's, 86's is 97's.

Then 100 (evals 0, 1, 49, 61, 63, 74, 75 re-run; `old_skill` linked to 55, 49 for eval 49, 57 for 74 and 75)
and 101 (87 and 88, first scored). **98 and 99 can't be passed from the workspace:** copy them to the
scratch tree, copy in the baselines named above, and run `grade.py` on the copies, or the nexus rows move.

Then 86 and 87 last (evals 16–20, 30–34, 38–54, 77–79 on the 21 reworked skills). Copy them to the scratch
tree, copy in the baselines (49 for 16, 19, 20, 38–46, 49–54; 62 for 30–33, 47; 60 for 34, 48; 81 for
77–79; 87 has its own), run `grade.py` on the copies, and leave eval 49 out of iteration 100, or its older
run wins the row. Eval 85's `with_skill` gradings must be copied from iteration 99, not re-graded: its check reads
git worktree paths, which a copy breaks. Build the list in bash; zsh passes an unquoted `$LIST` as one word.

**Never pass:** 102 (87 and 88 against the text before the change); 51–54 and 88–97 (superseded intermediate runs), or 60 and 61 whole (another branch's
development runs landed there by an `--iteration` collision; see
[[eval-workspace-shared-across-sessions]]). Sub-folders such as `iteration-58/reverted-cuts/` and
`iteration-82/uncut-check/` hold runs of text that was not kept; aggregate.py skips them because
they don't start with `eval-`. It also skips an eval folder whose eval is no longer in
`evals/evals.json` (eval 15, retired with the harness folder on 2026-12-11).

**A partial re-run without a baseline** (`run.py --baseline-ref none`, as iterations 58, 82, 83, 85,
98 and 99 were run) must link each re-run eval's `old_skill` to the baseline its row used before, a symlink
into iteration 55 or 57, or the row loses its baseline columns.

**Record from a scratch tree**, not the shared workspace: a folder of symlinks named
`iteration-<n>`, so `aggregate.py` writes its workspace copies of the benchmark and the scores there
and not into `skills-workspace/`. Before keeping a record, diff `evals/benchmark.md` and check that only the
re-run evals' rows moved; another branch's grader fix can re-grade an old iteration in place (eval
47 in iteration 49 on 2026-11-21) and a record taken then carries that change into an unrelated PR.
If iteration 49 is ever deleted for disk space, rows from it can no longer be rebuilt: replace
re-scored rows by hand instead.
