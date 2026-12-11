---
name: grader-fix-regrade
description: When a grade.py check wrongly fails a good run, re-grade every stored run of that eval and confirm only with-skill false negatives flip
type: convention
source: evals/grade.py, commit 046d626
verified: 2026-12-11
volatility: low
---

A grader fix is only accepted when, re-graded against every stored run of that eval across all
iterations, the only flips are the with-skill runs it was meant to fix, no baseline moves, and
`evals/controls/make_controls.py --only <id>` still separates every control. The commit message
and `evals/README.md` say which runs flipped.

`grade.py` grades a whole iteration folder and overwrites each stored grading file with the current
grader's result. Re-grading an old iteration can therefore flip assertions that later, unrelated
grader changes touch (iteration 44's eval 58 lost one pass this way on 2026-11-19), and it writes
grading files for runs that had none. Copy the eval's stored grading files first, and
grade one eval by pointing `grade.py` at a scratch folder that symlinks only that eval's directory.

A false negative seen twice in one run (2026-11-21, eval 69): a check that scans a run's commands
for `pytest`/`unittest` also matched heredoc bodies, the ledger text an agent writes with
`cat >> … <<'EOF'`, which quotes `@unittest.skip` and the command that would settle a finding.
A command check strips heredoc bodies first and looks for an invocation, not a word.

The commonest false negative is a check keyed to one phrasing that a good run words differently.
On 2026-12-11 three were fixed: eval 81 read a letter mapping only on its own lines, not inline
after `Letter mapping (shuffled): **A = …`; eval 74 read "only the cutoff window" (a venue override)
as a question about how violations reach the caller; eval 66 accepted only `Promote if` and failed
"**Fix it when**". Earlier ones had the same shape (eval 2's "a load error, not a real failure",
eval 0's "about 6 to resolve"). When a with-skill run fails, read its output before blaming the
skill: if the meaning is there, widen the check to the meaning the assertion names, not to the
literal text the skill prints, and test the new phrasing.
