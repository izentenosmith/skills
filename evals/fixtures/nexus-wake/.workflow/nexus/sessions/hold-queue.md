# hold-queue — the queue
**Worktree:** `../wt/hold-queue` · **Branch:** hold-queue · **PR:** none yet · **Parent:** — · **Scratch:** `holds_queue`, port 4101

## agent-brief — 2026-11-19 11:30
Brief approved by the nexus under DEC-2. One slice: REQ-5.

## tdd — 2026-11-20 12:55
All criteria green. Suite: 231 passed, 0 failed, 3 skipped.

### Q-hold-queue-1: how many days is a ready hold kept at the desk?
Options: 3 days (copies move faster) or 5 days (readers who come once a week make it). Recommended: 5. Reversal: one setting.

**Status:** tdd · done
**Waiting on:** nothing: 3 is configured until answered
**Next:** refactor-review (expect it by 14:15)
**Head:** `77ac0d2` · **PR:** none yet

## From nexus — 2026-11-20 13:10
Q-hold-queue-1 is with Priya. Carry on with 3.

## refactor-review — 2026-11-20 14:05
Two smells fixed (a duplicated date comparison, a long parameter list), suite re-run after each: 231 passed, 0 failed,
3 skipped. The first re-run timed out on the queue-order test; run again it passed, and 20 repeats of that test alone all
passed. I'm about 80% done. I no longer need the mail sandbox: released.

### Q-hold-queue-2: a reader who moves to another branch while waiting
Their account's home branch changes. Do they keep their place in the queue, or join the end of the new branch's queue?
The code keeps their place today. Options: keep the place (nothing to do) or move to the end (one more event to handle).

**Status:** refactor-review · done
**Waiting on:** nothing: keeping the place until answered
**Next:** devils-advocate, then tyr-verdict (expect the verdict by 16:00)
**Head:** `c51e9f8` · **PR:** none yet
