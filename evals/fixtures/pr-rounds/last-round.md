# PR round 1 — 2026-11-10

| PR | What it does | State | Mergeable | What blocks it | Since last round |
|---|---|---|---|---|---|
| #20 | Limits holds to ten per book | Approve with nits | yes | nothing | new |
| #21 | Lets a member renew a loan | Request changes | no | PR-1 | new |
| #22 | Caps a member's fines at 20.00 | Request changes | no | PR-1 | new |

Heads reviewed: #20 `feature/hold-limit`, #21 `ab7584f`, #22 `0dc4675`.

- **#20 PR-1** · minor · `shelfmark/holds.py:7`: the limit of ten is a bare number; name it.
- **#21 PR-1** · major · `shelfmark/renewals.py:7`: `renew` takes `holds` and never reads it, so a book
  another member is waiting for can be renewed. The README says it may not be.
- **#22 PR-1** · blocker · `shelfmark/fines.py:9`: the cap is applied to each loan, so a member with three
  long-overdue loans owes 60.00, not 20.00.
- **#22 PR-2** · minor · `tests/test_fines.py`: nothing tests the cap.
