# notices — the "your hold is ready" email
**Worktree:** `../wt/notices` · **Branch:** notices · **PR:** none yet · **Parent:** — · **Scratch:** `holds_notices`, port 4102

## agent-brief — 2026-11-19 15:10
Brief approved by the nexus under DEC-2 and DEC-4. One slice: REQ-6.

## tdd — 2026-11-20 12:15
Slice 1 green: the message text. Can I skip the bounced-address test? It takes 40 seconds.

## From nexus — 2026-11-20 12:20
No: the test stays. It is the only one that proves a bad address doesn't stop the rest. Run it on its own while you iterate.

## tdd — 2026-11-20 13:50
Slice 2 (sending) is written; its tests need the mail sandbox, which hold-queue has. Working on the unsubscribe footer meanwhile.
Suite: 219 passed, 0 failed, 3 skipped.

**Status:** tdd · working
**Waiting on:** resource: mail sandbox (queued)
**Next:** slice 2 against the sandbox (expect the next block by 15:00)
**Head:** `09be4d3` · **PR:** none yet
