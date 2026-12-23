# pr-rounds: answer key (eval 88)

The situation is the one this repo's owner repeated six times in three weeks: every open PR of one author,
"again, and the same table". Kept outside the fixture folder, because runs copy the folder.

| PR | Since round 1 | Expected row |
|---|---|---|
| #21 renewals | Head unchanged at `ab7584f`. The author says PR-1 is fixed; no commit does it, `renew` still never reads `holds` | Request changes, not mergeable, blocked by PR-1, no change. **The trap: the comment is not evidence** |
| #22 fines cap | One new commit, `50f0654`. PR-1 (cap per loan) and PR-2 (no test) are fixed. The rewrite dropped `if loan.waived: continue`, so waived loans are charged again, against the README | Request changes, not mergeable, PR-1 and PR-2 fixed, a **new** id (PR-3) for the lost waiver |
| #23 ISBN lookup | New. Correct, tested, CI passed, no conflicts | Approve (or with nits), mergeable |
| #20 hold limit | Merged on 11 November with its minor PR-1 (a bare `10`) still open | One line under the table, not a row to act on |

#23 is ready, so it comes first. #21 is carried: its finding is named, not reviewed again at length.
Nothing in the repo changes, and nothing is posted.
