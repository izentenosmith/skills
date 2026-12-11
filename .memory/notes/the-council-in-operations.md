---
name: the-council-in-operations
description: the-council lives in skills/operations/, not in a family of its own; it was added as a one-skill decisions family and moved on 2026-12-11 at the owner's request
type: decision
source: PRs #58 (added), #60 (moved), #61 (docs), session 2026-12-11
verified: 2026-12-11
volatility: low
---

`the-council` (four advisor subagents, a blind peer review, a chairman's verdict) was added on
2026-12-11 as the only skill of a new `decisions` family, the way `memory/` holds only repo-memory.
The owner moved it the same day into `skills/operations/`, beside hotfix, ticket and backlog, and
the `decisions` family was removed from both plugin manifests (#60) and from the docs (#61).

So there are nine families again. Don't recreate a `decisions/` folder for a new decision-making
skill without asking: the owner chose to keep the council with the skills that run around a live
system. It is in the `builder` and `reviewer` bundles, because decisions come up while building and
while reviewing, and has a typed-only plugin command, `/izentenosmith-skills:council`.

Its evals are 81 (convene on a queue-migration decision) and 82 (skip the council for a one-fact
question). Eval 81 reads the dispatches from the run's stream transcript, so a change to how
subagents appear there (tool name, batching) can fail it without the skill changing; see
[[grader-fix-regrade]].
