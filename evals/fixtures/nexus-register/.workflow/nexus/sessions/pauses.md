# pauses — pausing an order
**Worktree:** `../wt/pauses` · **Branch:** pauses · **PR:** none yet · **Parent:** — · **Scratch:** `bakery_pauses`, port 4202

## agent-brief — 2026-12-02 10:20
Brief sent for approval (Q-pauses-1): 6 criteria.

## From nexus — 2026-12-02 10:35
Approved, DEC-4.

## tdd — 2026-12-03 14:40
Slice 1 green: a pause is saved with its two dates. Suite: 71 passed, 0 failed, 0 skipped.

### Q-pauses-2: is there a delivery on the last day of a pause?
**Stage:** tdd · **Blocks:** slice 2, the delivery list
| Option | Buys | Costs | Cost to reverse |
|---|---|---|---|
| **A** — no delivery; it starts again the next morning | "until Friday" includes Friday | one day less bread sold per pause | one comparison, and invoices' too |
| **B** — delivery on the last day | one day more | the customer comes back to bread they paused | the same |
**Recommendation:** A
**Checked:** DEC-1 to DEC-4 — none says.

**Status:** tdd · waiting
**Waiting on:** nexus: Q-pauses-2
**Next:** slice 2, the delivery list
**Head:** `5be0c13` · **PR:** none yet
