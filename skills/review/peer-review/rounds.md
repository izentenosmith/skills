# Rounds — several open PRs, reviewed again and again

> Companion to [SKILL.md](SKILL.md). Open it when the ask covers more than one PR, or asks where PRs
> stand "again": which can merge, which can't, what changed since last time. The reader has seen this
> table before. They want the difference, not the whole review a second time.

---

## 1. Find the last round

Look for the previous table or report in this conversation, then in the PRs' own review comments
(a posted review ends with `Reviewed at <sha>`), then in a file the user names. Take from it, per PR:
the head sha reviewed, the findings with their ids, and the recommendation. If there is none, this is
round 1: say so, and write `new` in the last column.

What a previous round says is a claim. Its sha is checked against the repository, and a finding is
only `fixed` when you have read the fix. A comment by the author saying it is done is a reason to
look, not evidence.

## 2. Spend the effort where something moved

Get each PR's current head, base, CI result and mergeability first, in one pass
(`gh pr list --limit 200 --json number,title,headRefOid,baseRefName,isDraft,mergeable,statusCheckRollup`, or the
branches themselves when there is no forge). Then:

| Since last round | Do |
|---|---|
| Head unchanged | Don't review it again. Carry its findings and recommendation. Read new replies on the PR: one may settle a question or show a finding was wrong. Refresh CI and mergeability |
| Head moved | [Re-review](SKILL.md#re-review-verifying-the-fixes): the open findings, then the delta and every function it touches. Use `git range-diff` when it was rebased, so other people's commits aren't read as the author's |
| Base moved | Check it still merges cleanly, and whether what landed touches the same code |
| New PR | A full review at its own tier |
| Merged or closed | One line under the table. Open findings it merged with are named there |

**Keep it to this skill.** A repeat round does not run `pr-prep`, `code-xray`, `test-review` or
`concurrency-review` again. Run one only when the delta trips its trigger or the user asks. When the
user asks for "only the code review", leave out the risk map and history signals too, and say so in
Coverage.

## 3. The table comes first

Same columns, same order of columns, every round:

```markdown
# PR round <n> — <date>

| PR | What it does | State | Mergeable | What blocks it | Since last round |
|---|---|---|---|---|---|
| [#12](<url>) | <one plain phrase> | <recommendation> | yes / no / not verified | <PR-n, CI, conflict, a parent PR — or "nothing"> | <what changed, or "no change"> |

**Merged or closed since:** #9 merged; its PR-2 (minor) is still open.
```

- **Order the rows** ready to merge first, then by how little is left to do.
- **State** is exactly one of the four recommendations in [report.md](report.md#the-recommendation).
- **Mergeable** is `yes` only when the recommendation is *Approve* or *Approve with nits*, CI passed on
  the current head, it merges cleanly, and any PR it is stacked on has merged. If you could not check one of
  these, write `not verified` and say which. It is advice; a person merges.
- **Since last round** counts findings by outcome (`PR-1 fixed, PR-4 new`), and names a head that moved
  without touching any finding.
- Finding ids belong to their PR and carry over: `#12 PR-3` means the same defect in every round.

## 4. Below the table, only what is new

For each PR whose head moved or that is new: the outcome of each earlier finding in one line, then the
new findings in full, as in [report.md](report.md#re-review-template). An unchanged PR gets nothing
here. Its row already says so, and its findings are in the round that found them.

End with one Coverage paragraph for the round: which PRs were read and at what depth, which were
carried without re-reading, and what could not be checked.

**When the user says to post,** post per PR only what is new for that PR, and end each comment with
`Reviewed at <sha>` so the next round can start from it. A PR with nothing new gets no comment.
