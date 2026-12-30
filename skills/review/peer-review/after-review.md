# After the Review — Posting, Fixing, Re-reviewing

> Open this when the user asks for one of the three. A review on its own ends at the report.

---

## Posting and fixing

**Posting** (`--comment`, or "leave the comments on the PR"). Posting is an outward action. If the
request didn't already ask for it, show the comments and confirm first. Post one inline comment per
unique finding. Include a suggestion block only when committing it fixes the issue entirely; for a
larger fix, describe it instead. Link code with the full commit SHA. Never approve, request
changes, or merge on the platform unless the user asks for exactly that.

**Fixing** (`--fix`, or "apply the fixes"). Fix only verified findings. A fix built on a
hallucinated defect introduces a real one (R28). Apply fixes in severity order, one finding at a
time, with the smallest change that resolves it. Say what each fix changes and what it leaves
alone. Run the relevant tests after each. A bug fix with no
covering test gets a red test first. Evolvability fixes follow the
`refactor-review` discipline: behaviour frozen, green
before and after. Then re-report every finding with its outcome: `fixed`, `skipped` (real, not
applied, and why), or `no_change_needed` (it turned out wrong). Through the findings tool, re-call
it with an `outcome` on each.

A fix that is urgent in production goes through `hotfix` instead. A finding that is really a design
question goes to `architect-deep-dive`.

---

## Re-review

Finding defects is worth far less if nobody checks the fixes (R14). Given the earlier findings, from
the PR thread or a previous report, and a new revision:

- [ ] For each earlier finding, record exactly one of: **fixed**, **partly fixed** (what's left),
  **not fixed**, **withdrawn** (it was never a defect; say so plainly), or **deferred** (the reason,
  and a tracked issue rather than a promise).
- [ ] Review the delta since the last review, plus every function it touches, through the tier's
  lenses. A fix is new code, and fixes are where new defects hide. A new defect gets a new id. Never
  reuse an old one.
- [ ] Carry forward the recommendation rule. *Approve* needs every blocker fixed or
  withdrawn, and every major fixed, withdrawn, or deferred with an issue.
