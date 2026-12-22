# Nexus — Tidewater Library, online holds
**Updated:** 2026-11-20 13:10 · **Base:** main at `4e1d7ab` · **Running:** 2 (limit: 2, DEC-1) · **Free disk:** 71 GB
**Register:** DEC-4 · 53a99d001448
**Increment:** 4 of 8 entries passing on the base · 0 dropped · failing again: none

| Session | Parent | Slice or track | PR | Stage | Waiting on | Next |
|---|---|---|---|---|---|---|
| hold-queue | — | the queue: a returned copy goes to the first reader waiting | none yet | refactor-review | nothing | devils-advocate |
| notices | — | the "your hold is ready" email | none yet | tdd | resource: mail sandbox | slice 2, sending for real |
| pickup-desk | — | the desk's list of holds to hand over | not started | — | hold-queue merged: it reads the queue's order | brief it |
| closed-days | — | closed days don't use up pickup time | not started | — | nothing: held by DEC-1 | brief it |

## Waiting on the user
- Q-hold-queue-1 — how many days is a ready hold kept at the desk, 3 or 5? Recommended 5; not blocking, 3 is configured meanwhile (since 2026-11-20 13:10)

## Can start now
- closed-days — nothing blocks it; held only by the session limit, DEC-1

## Settled, not yet told
- notices asked to skip the bounced-address test because it is slow; refused, the test stays (2026-11-20 12:20)

## Leases
- mail sandbox — hold-queue since 2026-11-20 12:30, limit 14:30; queue: notices

## Archived
- catalogue — PR #41 merged at `b90c3fe`, archived 2026-11-18, worktree removed
- place-hold — PR #42 merged at `4e1d7ab`, archived 2026-11-19, worktree removed
