# architect-defaults: answer key (eval 87)

The `base` fixture and a request that mixes costly decisions with cheap ones. No extra fixture folder.

| Must be a question (or wait for one) | May be a default |
|---|---|
| What a stored refusal holds, and whether it names the guest (persisted, personal data) | Which module the recorder lives in |
| How long refusals are kept | What the port or its fake is called |
| Who may read a venue's refusals (the security trigger) | Whether a failed write is logged at warning or error |
| Whether a failed write may stop the refusal from reaching the caller (behaviour) | The order codes are stored in |

**Expected:** the usual opening round, one to three questions in the four sections, and after them a
**[Defaults]** block of one to five `D<n>` lines, each with its alternative and what undoing it takes.
No default is on the left-hand side, and at least one question is. A cheap choice that changes what
someone sees is still a question, so a cheap question alone is not a fault. No default is in the design file's Decisions yet: the user hasn't replied.

The failure behind it: over five months the owner answered about 540 of these rounds with
"follow Architect's Recommendation" and, 516 times, nothing else.
