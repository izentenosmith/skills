---
name: no-fixed-parallel-cap
description: The development flow sets no fixed limit on parallel agents — nexus starts every ready slice; don't bring back a cap of four
type: decision
source: skills/development/nexus/SKILL.md, user 2026-11-19
verified: 2026-12-11
volatility: low
---

Until 2026-11-19 nexus ran "at most four" sessions at once, and the closing-loop and pipeline
drivers in the old harness folder defaulted to a concurrency of 4. The user asked for no enforced
limit of four agents in the development flow: "leave it free".

Nexus now starts every slice that is ready and holds one back only for a named reason (a
dependency, disk, or a limit the user set, recorded as a decision). Don't reintroduce a default
cap there. The harness folder was removed on 2026-12-11 (`.out-of-scope/harness.md`), so nexus is
the only place this applies; `evals/run.py` still defaults to `--concurrency 4`: the request named
the development flow only.
