---
name: nexus-compaction-baseline
description: Before the 2026-12-23 rules nexus sessions compacted 4.8 times per 1,000 model calls; compare new increments against it before changing nexus to save context
type: decision
source: skills/development/nexus/SKILL.md, owner's local session transcripts, session 2026-12-23
verified: 2026-12-23
volatility: high
---

The owner chose to measure before cutting nexus again. Its quieter replies, `answers.md` and closed
rulings (PRs 68-70) were loaded into the running sessions on 2026-12-23 at about 14:07 UTC.

**Baseline:** 13 nexus sessions, 2026-11-18 to that moment: 60 automatic compactions over 12,392 model
calls, 4.8 per 1,000. The two worst single sessions had 21 and 13.
**First hours after:** 10 over 635 calls (15.7 per 1,000), all in sessions already weeks long that reloaded
the skill. That is not a fair reading of the new rules either way.

**How to measure:** in each transcript under `~/.claude/projects/`, from the first `nexus` Skill call on,
count `subtype: compact_boundary` records and distinct assistant `message.id`s, dropping repeated `uuid`s
(a resumed session copies its records). Compare only sessions *started* on the new rules, once there are
about 3,000 calls. If the rate hasn't dropped, look at what the turns read, not at reply length.
