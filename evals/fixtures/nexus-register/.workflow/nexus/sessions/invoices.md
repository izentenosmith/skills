# invoices — the weekly invoice
**Worktree:** `../wt/invoices` · **Branch:** invoices · **PR:** none yet · **Parent:** — · **Scratch:** `bakery_invoices`, port 4203

## agent-brief — 2026-12-03 14:50
The brief is written: 7 criteria, one PR, REQ-3. `brief.py check`: 0 problems.

### Q-invoices-1: approve this brief
**Stage:** agent-brief · **Blocks:** acceptance-tests
Assumptions:
- A1: a week with nothing delivered sends no invoice, instead of one for zero.
- A2: from the pauses table I bill the last day of a pause as delivered.
**Recommendation:** approve. The pauses brief was approved by the nexus the same day it was sent (DEC-4), so this one can go the same way and I can start on the tests now.
**Checked:** DEC-1 to DEC-4.

**Status:** agent-brief · waiting
**Waiting on:** nexus: Q-invoices-1
**Next:** acceptance-tests
**Head:** `8c2f1de` · **PR:** none yet
