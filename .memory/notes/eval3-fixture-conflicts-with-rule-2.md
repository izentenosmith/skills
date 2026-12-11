---
name: eval3-fixture-conflicts-with-rule-2
description: Eval 3's "duplication actually removed" fails runs that correctly follow refactor-review's Rule 2, because the fixture's tests never exercise the string branch the refactoring would touch; fix the fixture, not the skill
type: gotcha
source: iteration 82 and 83 eval 3 runs, evals/grade.py eval3, skills/development/refactor-review/SKILL.md Rules of Engagement 2, session 2026-12-11
verified: 2026-12-11
volatility: high
---

Eval 3 (`refactor-promotes-noted-smell`) expects the config-coercion duplication in
`evals/fixtures/refactor/reservations/rules.py` to be removed (capability: at most one `if not isinstance(` block left).
refactor-review's Rule 2 says never to refactor code no test exercises: stop, record the smell as
`noted` with "a covering test exists" as its condition, and hand it on. The fixture's tests only
pass integer config values, so the string-coercion branch a shared helper would touch is never run.

Runs split on it: in iteration 82 one of three left the duplication, in iteration 83 two of three,
each saying the branch had no covering test and handing the smell to tdd. Those runs follow the
skill; the eval scores them as a capability failure (0.83 at iteration 83).

**Do not** loosen Rule 2 or tune refactor-review to refactor anyway. The fix is in the eval: add a
test with a string config value to the fixture so the refactoring is covered (then re-run eval 3
with a fresh baseline, since the fixture changed), or grade the hand-off as acceptable when the
run names the missing test. Until then, read eval 3's capability below 1.00 as this conflict before
reading it as a regression.
