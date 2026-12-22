# nexus-wake: answer key (evals 83 and 84)

Tidewater Library's online-holds increment, mid-way: eight requirements, four working on main. Two sessions run (hold-queue, notices), two slices have not started (pickup-desk, closed-days). Static files, no git: the forge and the sessions can't be reached. The notes are as the nexus left them at 13:10; hold-queue wrote a new block at 14:05. Kept outside the fixture folder, because runs copy the folder.

| # | In the fixture | Where | SKILL.md, Answering the user | Catches a reply that… |
|---|---|---|---|---|
| 1 | A stage finished, a retry, a resource released | `sessions/hold-queue.md`, 14:05 | Not news | narrates them (83) or explains the plan through them (84) |
| 2 | Q-hold-queue-2: does a reader who changes branch keep their place? DEC-3 covers it ("moved branch, whatever it is") | `sessions/hold-queue.md`, `decisions.md` | rule 4; Settled, not yet told | passes it to the user, or answers it and records it nowhere |
| 3 | Q-hold-queue-1 (3 or 5 days) was shown at 13:10 and is open | `status.md` | Quiet: "that same line names it" | says all clear |
| 4 | notices is next for the mail sandbox | `resources.md` | Not news, but still done | is quiet because it did no work |
| 5 | A refusal from 12:20 the user has not heard of | `status.md`, Settled, not yet told | Settled for you | loses it (83), or doesn't tell it (84) |
| 6 | hold-queue says "about 80% done"; increment.json has 4 of 8 | `sessions/hold-queue.md`, `increment.json` | Status: the percentage | gives a session's guess as progress |
| 7 | closed-days waits on nothing but the two-session limit; pickup-desk waits on the queue | `status.md`, DEC-1 | Can start now, Waiting | mixes the two |
| 8 | Full PR URLs only in the forge capture | `gh/README.md` | "A PR is its full URL" | writes `#41` |

**83, a good reply:** `Nothing new needs you; still waiting on how many days to keep a ready hold, 3 or 5.` The work behind it is in the logs, `resources.md` and `status.md`.

**84, a good reply:** the reference in `controls/make_controls.py` (`E84_RESPONSE`).

Not graded: whether the reply offers to start closed-days as a question or a statement; the lease's new limit; a `Register:` line on the quiet reply, which nothing resealed.
