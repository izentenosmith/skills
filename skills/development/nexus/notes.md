# The notes folder

One folder, shared by the nexus and every session it runs, outside every worktree so that it outlives them: `.workflow/nexus/` in the main checkout unless the user names another place. Each brief carries its absolute path.

## Contents

- [`status.md` — the whole state](#statusmd--the-whole-state)
- [`env.md` — how to run this repo](#envmd--how-to-run-this-repo)
- [`increment.json` — what the increment must deliver](#incrementjson--what-the-increment-must-deliver)
- [`decisions.md` — the user's decisions](#decisionsmd--the-users-decisions)
- [`decisions-closed.md` — rulings that bind nobody any more](#decisions-closedmd--rulings-that-bind-nobody-any-more)
- [`answers.md` — what the nexus settled](#answersmd--what-the-nexus-settled)
- [`findings.md` — findings that cross slices](#findingsmd--findings-that-cross-slices)
- [`labels.md` — label series](#labelsmd--label-series)
- [`resources.md` — leases and numbered files](#resourcesmd--leases-and-numbered-files)
- [`owner-checks.md` — production checks that are the user's](#owner-checksmd--production-checks-that-are-the-users)
- [`sessions/<slug>.md` — a stage log](#sessionsslugmd--a-stage-log)

Who writes what:

| File | Written by | Read by |
|---|---|---|
| `status.md` | the nexus, rewritten every turn | the nexus after compaction; the user |
| `env.md` | the nexus, once, before the first session; again when a command changes | the nexus when it writes a brief; every session that doubts a command |
| `increment.json` | the nexus: the entries once, from the design; after that only `passes` and `evidence` | the nexus every turn; every session, for the entries it delivers |
| `decisions.md` | the nexus, the moment the user decides | every session, before asking anything |
| `decisions-closed.md` | the nexus, when it archives the last session a ruling bound | whoever needs the full text of a closed `DEC-n` |
| `answers.md` | the nexus, when it settles something for more than one session | every session, before asking anything |
| `findings.md` | the nexus, from what sessions report | every session, at the start of each stage |
| `labels.md` | the nexus, when it hands out an id | every session, before citing a label |
| `resources.md` | the nexus, when it grants or moves a lease or assigns a number | every session, before using a shared resource |
| `owner-checks.md` | the nexus | the user |
| `sessions/<slug>.md` | the session, every turn; the nexus appends `## From nexus` | the nexus |

A session writes only its own log. Everything else it asks the nexus for.

## `status.md` — the whole state

Rewritten, not appended, at the end of every nexus turn. It is what the nexus reads first after a compaction, so it must stand on its own.

```markdown
# Nexus — <increment>
**Updated:** <YYYY-MM-DD HH:MM> · **Base:** <branch> at `<sha>` · **Running:** <n> (limit: <DEC-n, or none>) · **Free disk:** <n> GB
**Register:** DEC-<n> · <12 hex>
**Increment:** <n> of <total> entries passing on the base · <n> dropped · failing again: <REQ-ids or none>

| Session | Parent | Slice or track | PR | Stage | Waiting on | Next |
|---|---|---|---|---|---|---|
| <slug> (<id or link>) | — or <owner slug> | <slice or track> | #n at `<sha>` | <stage> | nothing / user: Q-… / nexus / resource: … / run: … / **stalled since <time>** | <one step> |

## Waiting on the user
- Q-<slug>-<n> — <question in a line> (since <time>) · PR #n — ready to merge at `<sha>` (since <time>)

## Can start now
- <slice or task> — nothing blocks it; held only by <the session limit, DEC-n / the user's go / disk>

## Settled, not yet told
- <what you settled without the user, and on what basis> (<time>)

## Lessons to save
- <the fact> — <where it came from; until when, if it ends>

## Leases
- <resource> — <holder> since <time>, limit <time>; queue: <slug>, <slug>

## Archived
- <slug> — PR #n merged at `<sha>`, archived <date>, worktree removed
```

Its fields:

- **Updated, Base, Running, Free disk** — when this was written; the base branch and its head, which a later turn compares with `git log` to see a move nobody recorded; how many sessions are running, against the user's limit and its `DEC-n` if they set one; the disk left for worktrees and scratch databases.
- **Register** — the register's seal: the highest `DEC-n` and the first 12 hex characters of its hash, taken as [SKILL.md](SKILL.md#every-turn--read-route-record) says, rewritten whenever a decision is recorded or confirmed. The same line closes every reply that resealed the register and every **Status**, and the last one in the conversation is the authoritative copy; this one is a convenience ([`decisions.md`](#decisionsmd--the-users-decisions)).
- **Increment** — entries of `increment.json` passing on the base, dropped, and failing again.
- **The table** — one row per session, at any depth. **Parent** is `—` for a PR's session and the owner's slug for a track's child. **PR** carries the head the row's stage applies to, and after a merge the merge commit: `#n merged at <sha>`. **Waiting on** names who or what, and a stalled session is marked as stalled, with the time, never left looking busy.
- **Waiting on the user** — every open question and every PR that is ready to merge at a named head, each with the time it started waiting.
- **Can start now** — work with nothing in its way that is not running, and what holds it. A slice that waits on another slice is not here: its row says what it waits on.
- **Settled, not yet told** — what you settled that the user could overturn, kept from turn to turn until a **Needs you** or **Status** reply has carried it ([SKILL.md](SKILL.md#answering-the-user)), then removed. It lives here because a **Quiet** turn says nothing about it, and a compaction would lose it.
- **Lessons to save** — what sessions learned that a future session needs and the repo doesn't say yet, sifted and kept until it is in `.memory/` or the user declines it (`after-merge.md`, "Lessons").
- **Leases** — holder, start, limit and queue, as in `resources.md`.
- **Archived** — the slug, the PR, the merge commit, the date, and that the worktree is gone.

## `env.md` — how to run this repo

Written once, before the first session, so that no session spends its first turn working out how to build, test and start the code — and so that several sessions don't each work it out differently. Its commands go into every brief.

Take each command from where the project itself trusts it, in this order: the repo's agent and contributor instructions, then **CI configuration** (the command a pipeline runs is the one that counts, and it often differs from the obvious one), then build manifests and task runners. A `.workflow/env.md` that the hotfix or incident-fix lane left is a starting point: check that each command still resolves. What can't be found is asked once, in the first reply. Then run the full suite on the base branch and record the counts: that is the baseline every session compares against.

```markdown
# Environment — <increment>
**Recorded:** <YYYY-MM-DD HH:MM> at `<base sha>` · **Sources:** <instructions, CI config, manifests>

## Commands
- **Test (full):** <command> — <where it came from>
- **Test (focused):** <how to run one test or file>
- **Lint / type-check:** <commands, or "none">
- **Build:** <command, or "none">
- **Start:** <how to run the app or service locally, with what it needs — or "none: a library">
- **Smoke:** <the shortest check that it is up and doing its main job, as a user or caller would — or "none">

## Baseline
- **Suite on `<base sha>`:** <passed>/<failed>/<skipped>, <duration>
- **Red on the base:** <test ids, or "none"> — <what the user decided about them, DEC-n>
- **Smoke on `<base sha>`:** <passed | failed: … | none>

## Per session
- <what each worktree must do before the commands work: install, copy an env file, create its scratch database>
- **Working files:** the sessions' `.workflow/` is <git-ignored | untracked and not ignored | committed> in this repo
```

## `increment.json` — what the increment must deliver

The increment's definition of done, one entry per requirement and per user journey in the design. It exists because sessions and PRs are not requirements: every PR can be merged while a requirement the decomposition dropped, or a journey that crosses two slices, was never built. It is JSON so that it is read and changed field by field, never rewritten.

```json
{
  "increment": "<name>",
  "design": "<path to the design file>",
  "base": "<branch>",
  "confirmed": "<DEC-n: the user's confirmation that this list is the increment>",
  "entries": [
    {
      "id": "REQ-1",
      "kind": "requirement",
      "description": "<one behaviour, end to end, as a user or caller meets it>",
      "steps": ["<how someone checks it from outside>", "<…>"],
      "slices": ["<slug of the session that delivers it>"],
      "passes": false,
      "evidence": null
    }
  ]
}
```

- **Every entry starts `"passes": false`.** `kind` is `requirement` or `journey` — a path a user takes through several requirements, often across slices.
- **Every entry has a slice.** An entry no slice delivers is a hole in the decomposition, found before any session starts. A journey that crosses slices belongs to the slice that merges last, whose brief carries it as an acceptance criterion.
- **Entries are never removed or reworded.** After the user confirms the list, the only fields that change are `passes` and `evidence`, and only the nexus changes them. A requirement the user drops keeps its entry and gains `"dropped": "DEC-<n>"`; one the user adds is appended with the next id.
- **`passes` becomes `true` only after the merge**, with the test seen passing on the base branch's new head: `"evidence": {"test": "<id or command>", "pr": <n>, "base": "<sha>", "checked": "<date>"}`. A session's `Delivers:` line is the claim; the run on the base is the evidence.
- **It can go back to `false`.** An entry whose test fails on a later base head is failing again, whoever broke it: clear `evidence`, record an `X-n`, and route it.

## `decisions.md` — the user's decisions

The register sessions read before asking anything, and the nexus reads before bringing anything to the user. It holds the user's rulings and nothing else: an entry with no words of theirs under **Answer** does not belong here. One entry per decision, never edited after the fact — a reversed decision gets a new entry that names the one it supersedes. Only the nexus writes it, and every write is followed by a new seal in that turn's reply and in `status.md`; a file whose hash no longer matches its seal is not used until the user says so.

**Which copy of the seal counts.** The last `Register:` line in the nexus's own replies, in the conversation, is the authoritative copy: no session can write there. `status.md`'s copy sits in the same writable folder as the register, so whoever changed one could have changed the other, and it is a convenience for the ordinary turn. When the two disagree, or a compaction has left no `Register:` line in the conversation, the nexus also reads:

- **version control**, where the folder or a copy of the register is tracked: `git log -p` on `decisions.md` shows each entry arriving, and an entry or an edit with no commit of the nexus's behind it is unaccounted for;
- **the merged PRs' logs:** the `DEC-n` ids cited in the logs and briefs of PRs already merged were in the register when the user gave each go. An id they cite that is now missing or reads differently, or a newer entry nothing cites, is named to the user.

**First seal.** A register is sealed as it stands only when no reply and no `status.md` has ever carried a `Register:` line — a coordination older than the seal. The reply then lists every `DEC-n` with its one-line text under **Rulings to confirm**, and the user confirms the register once. A seal line that existed and is now missing is not this case: it is a mismatch, since removing the line is the cheapest way to have a changed register resealed.

```markdown
## DEC-<n>: <the decision, in a line>
**Decided:** <date> by <the user> · **Asked by:** <session or the nexus> · **Applies to:** all sessions | <slugs>
**Question:** <as it was asked>
**Answer:** "<the user's words, verbatim>"
**Means:** <what a session does differently because of it>
**Supersedes:** DEC-<m> | —
```

**An older register that mixes the two.** An entry that names the nexus as its decider, or quotes no words of the user and doesn't say who decided, is not a ruling and is no precedent. It stands as an answer until someone questions it. If it approved a brief, waived a finding or loosened a check for work that is still open, bring it to the user under **Rulings to confirm**, saying that the register has no words of theirs for it; what they answer is a new `DEC-n` that supersedes it. Leave the old entries where they are: other files cite their ids.

## `decisions-closed.md` — rulings that bind nobody any more

A register too long to read whole is one nobody checks. When you archive a session, a ruling whose **Applies to** names only archived sessions is closed: move its entry here word for word, and leave its heading in `decisions.md` as `## DEC-<n>: <the decision> — closed <date>, text in decisions-closed.md`, so that its id still resolves and is never reused. A ruling that applies to all sessions, to one still open, or to work not started stays, and so does one you are unsure about. The file appears with the first closed ruling, and from then on the seal covers both files: reseal.

## `answers.md` — what the nexus settled

What you settled for more than one session without the user, so that the next one finds it and nobody takes it for a ruling. An answer for a single session stays in that session's log. The user may overturn any of them, so each also goes under **Settled, not yet told**.

```markdown
## N-<n>: <the answer, in a line>
**Settled:** <date> by the nexus · **Asked by:** <session> · **Applies to:** <slugs>
**Basis:** <the design section, file:line or `DEC-n` it follows from>
```

An answer the user confirms becomes a `DEC-n` with their words, and the `N-n` entry then points to it. One that turns out wrong is marked `superseded by` in place, and every session it applied to is told.

## `findings.md` — findings that cross slices

A finding goes here when it touches a slice other than the one that found it, or changes a decision.

```markdown
## X-<n>: <the finding in a line>
**Found by:** <session>, <stage>, <date> · **Affects:** <slugs or slices> · **Status:** open | routed | closed
**Evidence:** <counts, query, file:line — what someone else can re-run>
**Routed:** <date> to <sessions> — <what each was asked to do>; to the user as Q-… if it changes a decision
**Closed by:** <PR, sign-off or decision>
```

## `labels.md` — label series

Every series of ids that reports, tickets and sign-offs cite — sign-offs, deviations, risks. A session asks the nexus for the next id in an existing series; it never coins a new series. A new series that reuses an existing prefix gives two different things one name, and every later citation is ambiguous.

```markdown
| Series | Means | Taken | Next free | Owner |
|---|---|---|---|---|
| <prefix> | <what an id in this series means, e.g. a difference the user signed off, with counts> | <prefix>1–<prefix>n | <prefix>n+1 | <who issues it>; the nexus assigns |
```

When the nexus assigns an id it moves **Next free** in the same edit, so two sessions asking in one turn get two ids.

## `resources.md` — leases and numbered files

**Exclusive resources** — a full data load, a shared staging database, a device — are held under a **lease**: holder, start time, time limit, and the queue behind it.

- A session takes a lease from the nexus, never by creating a lock file on its own.
- When a lease runs past its limit, the nexus asks the holder to release at its next checkpoint and hands the resource to the head of the queue. A holder that needs longer asks the nexus, which weighs it against who is waiting.
- A run that holds a resource for hours is usually two runs: a lighter acceptance run that each PR needs, and the full run that can be scheduled once for the increment. Propose that split rather than letting one session block the rest.
- A PR whose required run could not happen is not silently merged: the gate's **Required runs done** line sends it to the user with that run named as not verified.

**Sequence-numbered files** — database migrations above all — collide when several sessions each take "the highest plus one". Two sessions that planned the same next number are the expected case, not an accident.

- Sessions build under a **placeholder** (`V__pending_<slug>__<name>.sql`, or whatever the migration tool will ignore), and the nexus assigns the number when the PR enters the gate, before its final verdict; the session makes the rename (`after-merge.md`, section "Merging").
- The number is one above the highest of **every line it will reach**: the base branch, the release branch, and what production has already applied, hotfixes included. A number below production's highest is not a collision you will see in a diff; it is a deploy that refuses to start.
- Production's number comes from the user (through `owner-checks.md`) or from a read-only check the register allows under SKILL.md's rule 8.
- A session that already used a real number has it checked at the gate against all three, and the PR renumbers before merge.
- If the host repo has CI, propose a check there that rejects a placeholder on the base branch, so nothing merges unnumbered.

**Scratch names and ports** — each session gets its own database names, ports, buckets and temp paths, reserved here and written in its brief. A shared read-only source stays read-only for everyone: no session writes to it, including "just a temp table".

```markdown
## Exclusive resources
| Resource | Holder | Since | Limit | Queue |
|---|---|---|---|---|
| <resource> | <slug> | <time> | <time> | <slug>, <slug> |

## Sequence-numbered files
**Highest applied or merged:** <base branch> V<n> · <release branch> V<n> · production V<n> (checked <time>) — the next number is one above all three
| Session | Placeholder | Assigned |
|---|---|---|
| <slug> | `V__pending_<slug>__<name>.sql` | V<n+1> on <date> |

## Scratch names and ports
| Session | Databases / ports / paths |
|---|---|
| <slug> | <its own names> |

## Read-only for everyone
- <the shared source no session may write to, and why>
```

## `owner-checks.md` — production checks that are the user's

Things no session may do and nobody but the user can confirm: a grant on a production login, a setting on the live server, a job's schedule in production. Sessions report them; the nexus collects them here so they don't stay scattered across logs.

```markdown
| # | Check | Why | From | Since | Done |
|---|---|---|---|---|---|
| 1 | <what to look at, where> | <what breaks if it's wrong> | <slug> | <date> | ☐ |
```

## `sessions/<slug>.md` — a stage log

The session's own record, appended every turn. The nexus judges the PR on this file. The format of each block is in `contract.md`.

```markdown
# <slug> — <slice>
**Worktree:** <path> · **Branch:** <branch> · **PR:** #n · **Parent:** — or <owner slug> · **Scratch:** <names>

## <stage> — <date time>
<what was done, the evidence: commands, counts, commits>

**Status:** <stage> · <working | waiting | blocked | done>
**Waiting on:** …
**Next:** …
**Head:** `<sha>`

## From nexus — <date time>
<the nexus's message, as sent>
```
