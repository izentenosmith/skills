# The harness: Python drivers that ran the skills headless

**The idea.** A top-level `harness/` folder (added in `9ba557b`) of Python scripts that drove the
skills through headless `claude -p` calls and enforced their rules in code: `loop.py` and
`pipeline.py` for the development pipeline and its closing loop, `fix.py` and `incident.py` for a
bug to a pull request, `postmortem.py`, `dbreview.py` and `dbworkflow.py` for the database skills,
`netreview.py` and `networkflow.py` for the networking skills, and `prreview.py` for one pull
request through every review skill. Eval 15 ran `loop.py` end to end.

**Why it's out.** The owner's decision, 2026-12-11: it duplicated what the skills already do, and
it cost maintenance with every skill edit (its tests, its eval, its staging mode in `evals/run.py`,
its CI jobs, and the skill text that pointed at it). No install path ever shipped it, and every
skill already carried the scripts it runs, so installed skills lose nothing. The checkers the
skills share (`ledger.py`, `redgreen.py`, `brief.py` and the ledger grammar) had their sources in
`harness/`; their sources now live in refactor-review, tdd and agent-brief (`skills/shared.json`),
and their tests in `evals/tests/`.

**What would reopen it.** A failure in a real session that the skills, run by an agent, cannot
prevent and only code driving them could, and the owner asking for that code.
