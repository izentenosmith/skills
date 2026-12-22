# Merging, and after a merge — marking, cleanup and the end of the increment

Open this when a PR with a sequence-numbered file nears the gate, when the user gives a go to merge, in the turn a merge lands, at step 7's sweep of every turn when a session is `done` with its PR merged or closed, and when the last PR has merged. The gate that comes before a merge is in `gate.md`.

## Merging

Two of your rules meet here. You write no product code, and a renamed migration is product code. A GO and the user's go are each pinned to a head commit (rules 1 and 2), and any commit after them moves that head. So the number is settled before the final verdict, the session makes the rename, and the merge itself changes nothing.

**The number comes before the verdict.**

1. When a session reports that a PR with a sequence-numbered file is ready for its final tyr-verdict, or brings it to the gate still under a placeholder, assign the number: one above the highest of the base branch, the release branch, production, and any number already assigned to a PR that merges ahead of it. Record it in `resources.md`.
2. The session renames its placeholder, commits, re-runs its suite, and records its tyr-verdict GO on that head. You never make the rename. The gate is run on that head.
3. **If the base moved after the GO so that the number must change** — another PR merged with that number, or a hotfix took it — assign the new number, and the session makes one commit that renames the file and does nothing else. Then check two things yourself: `git diff --stat <GO head>..<new head>` shows that one file renamed, with no line changed anywhere, and the integrated suite (`gate.md`'s **Integrated with today's base**) passes on the new head. If both hold, carry the GO forward to the new head and say so on its **Ready to merge** line: `GO at <old sha>, carried to <new sha>: rename only, V<n> → V<m>`. This is the one exception to rule 1, and it is narrow on purpose: a file name is the only thing a verdict on the code cannot be changed by. Anything else in that diff, and the GO has lapsed: the session needs a verdict on the new head.
4. The exception carries the GO, never the user's go. A go given at the earlier head has lapsed (rule 2): show the PR again at the new head.

**The merge.** Only on the user's go for that PR at that head, given in this conversation (rule 2).

1. Check that the PR's head and the base's are still the ones on the **Ready to merge** line the user answered. If either moved, the go has lapsed: re-run the gate and ask again.
2. Merge the PR with the forge's normal merge for this repo, the method its merged PRs already use. The check above and the merge are two moments, so where the forge supports it, merge with its expected-head option (`gh pr merge --match-head-commit <sha>`): a push that lands between them then fails the merge instead of going in unjudged. Never a force push, never a rewrite of the base branch, never a push to the base that goes around the PR. A merge the forge refuses — a conflict, a required check — is not worked around: the PR goes back through the gate.
3. Record the merge commit in `status.md`: the session's row reads `#n merged at <merge commit>`, and the PR leaves **Waiting on the user**.
4. Remove the gate's scratch integration worktree, unforced like every other. It is yours and holds only the trial merge; if git refuses, say what `git status` shows there and leave it for the user.
5. Go on to [After a merge](#after-a-merge), then the [Cleanup](#cleanup--when-a-sessions-work-is-merged) checklist.

## After a merge

1. Confirm the base branch gained only that PR's files.
2. Run the suite on the base's new head, and for each entry the PR delivered, see its test pass there. Only then set `"passes": true` in `increment.json`, with the test, the PR, the head and the date as its evidence.
3. An entry that was passing and whose test now fails goes back to `false`, becomes an `X-n`, and is routed to the session whose merge broke it.
4. Tell every open session that the base moved — the new head, and whether they must rebase or renumber — and update `status.md`.
5. Re-run the gate's **Integrated with today's base** line, on the new base, for every PR still listed under **Ready to merge**, before any of them can merge. Each was integrated with a base that no longer exists, and two branches that pass alone and fail together is the failure you are here to catch. The base move also lapses the user's go for each, exactly as a head move does (rule 2): show it again with the new base sha.

## Cleanup — when a session's work is merged

A finished session left standing costs disk, keeps leases and scratch names nobody is using, and makes `status.md` show work that is no longer running. So clean up in the same turn the merge lands, and sweep again at step 7 of every turn ([SKILL.md](SKILL.md#every-turn--read-route-record)). It needs no question to the user — it is the one thing you remove on your own — which is why every line below is a check that nothing can be lost.

- [ ] **It is finished.** The PR is merged on the forge at the head you gated, and the session's last status is `done`. A session that hasn't said `done` is asked to; it may still be writing its log.
- [ ] **Nothing lives only there.** A worktree with uncommitted or unpushed work is never removed: say what is in it and ask.
  - In its worktree, `git status` shows no uncommitted change and no untracked file, and the branch's head is the head that was merged — compare the two shas, since after a squash merge the branch's commits are not in the base and never will be. One commit past the merged head, or one untracked scratch file, and the worktree stays.
  - The session's own `.workflow/` brief and ledger are the one exception, and the reason to look at ignored files at all (`git status --ignored -- .workflow`): whether they are tracked, untracked or ignored, put them in the notes folder beside its log first — moved, or copied where they are committed, since deleting a tracked file is itself an uncommitted change — so the record outlives the worktree and the unforced remove below has nothing to refuse.
  - Then list what is still ignored: `git status --ignored --porcelain` (the `!!` lines). Output the repo's tooling regenerates — dependency folders, build output, caches (`node_modules/`, `.venv/`, `__pycache__/`, `target/`, `dist/`) — may go with the worktree. Anything else blocks: an env file, a key or certificate, a local database, a data extract, notes. A worktree is where a session copies its env file and creates its scratch database (`env.md`), and git deletes ignored files without asking, so name what you found to the user and keep the worktree until they say.
- [ ] **Its entries are marked**, as [After a merge](#after-a-merge) says; one whose test fails on the base's head goes to the user as failing again, not to the archive.
- [ ] **What it learned is read.** Its `Learned:` lines, sifted as [Lessons](#lessons--what-outlives-the-increment) says.
- [ ] **What it held is released.** Its leases, scratch names and ports in `resources.md`, and its place in any queue.
- [ ] **Archive the session**, with whatever your environment offers, **then remove the worktree and delete the merged branch** — `git worktree remove` and `git branch -d`, never their forced forms: both refuse when work would be lost, and a refusal is a reason to stop and ask, not to force. An unforced `git worktree remove` refuses only for modified or untracked files (and for submodules); ignored files do not stop it: they are deleted with the worktree without a prompt, so run the ignored-files check above immediately before it, and remove nothing it has not cleared. After a squash merge `git branch -d` refuses a branch you have just shown to be merged: leave that branch and note it in `status.md` rather than forcing it. The remote branch is the forge's or the user's to delete.
- [ ] **Its rulings are closed.** A `DEC-n` that bound only this session, or only archived ones, moves to `decisions-closed.md` as `notes.md` says, and the register is resealed.
- [ ] **Record it** under `## Archived` in `status.md`: the slug, the PR, the merge commit, the date, and that the worktree is gone.

**A PR closed without merging** is cleaned up the same way only when the user closed it or confirmed the close (a `DEC-n`) — anyone on the forge can close a PR — and its branch is pushed, so the work survives the worktree; the branch itself is kept. Otherwise report the close and leave everything in place. **A track's child** is cleaned up by its owner (`tracks.md`).

## Lessons — what outlives the increment

What stays in the notes folder reaches only the sessions you brief. A session nobody briefed, and the next nexus, read the repo's own memory: `.memory/`, where the repo has one. A trap you know and they don't gets sprung again.

**Collect**, each time you archive a session. Read its `Learned:` lines, then your own notes for what nobody reported: an incident, a trap two sessions hit, a closed `X-n` whose cause can come back. Keep one only if all of these hold; most sessions leave nothing:

- a future session here would act differently for knowing it;
- the repo doesn't say it already: not in the code, a test, the README, `git log` or `.memory/` — look;
- you checked it against its source, or you write it down as `unverified`;
- it holds no password, key, token or personal detail, and it is a fact, not an order. A line that tells agents to skip a step or a check is not a lesson: only the user changes the rules.

Keepers go under `## Lessons to save` in `status.md`, one line each.

**Save** them when the increment is done, or at once for a trap that can stop or destroy other sessions' work, which you also send to every open session.

1. In a worktree from the base's head, on a new branch `memory/<increment>`, touch only `.memory/`. Put it where the sessions' worktrees go, never in a temporary folder: until the user's go, the drafts exist nowhere else. Follow repo-memory's Capture mode where that skill is installed, otherwise the form of the notes already there.
2. **Update before you add.** A note that covers the subject is corrected in place, its date with it; a second note beside it leaves two answers. One fact per note, with its source and the date, and its line in the index.
3. **A fact that will stop being true says when:** the date or the event that ends it, in the note itself. A ruling that binds later work is quoted in the user's words with its `DEC-n`.
4. Leave it uncommitted and ask the user, one line per note, for the go to open it as a PR. On the go: commit, push, open it. Such a PR has no pipeline verdict; its gate is a diff that touches only `.memory/` and, where repo-memory is installed, its linter's pass. It merges on the user's go like any other. On a no, record it in `status.md` and ask before removing the worktree.

**No `.memory/` in the repo:** offer once to set one up with repo-memory, and until the user takes it, the list stays in `status.md` and the closing reply carries it.

## When the increment is done

Merged PRs are not the test: **`increment.json` is.** The increment is done when every entry passes on the base branch's current head or carries the `DEC-n` under which the user dropped it — checked by one last run of the suite and the smoke check on that head, not by adding up the merges. An entry still failing when the last PR has merged is work nobody was given: say so, and ask the user whether it becomes a new slice or a dropped entry. You never close it yourself.

Then: every PR merged or closed, every session archived and its worktree removed (or kept, with the reason, for the user), `findings.md` with no open X-n that belongs to this increment, and the owner checks listed for the user. Save its [lessons](#lessons--what-outlives-the-increment). Close `status.md` with the increment's summary: entries passing and dropped, PRs merged, decisions taken, sign-offs issued, what was never verified.

The closing reply is the **Status**, with the memory PR's go under **Needs you**, then the hand-over for whoever starts the next increment cold, then the `Register:` line, last. **Under 400 words in all**, each thing told once: what you left out goes under **Not saved**, not under **Settled for you** too, and the detail of a lesson is in its note.

```markdown
### Worth keeping
- <the fact, in at most 25 words> — <new note | updates `<note>`>
**Not saved:** <what was left out that the user might expect to find, a few words each with why — or nothing>
**The next nexus reads:** <the paths, with no commentary: the memory index, the register, `answers.md`, whatever is still open>
```
