---
name: github-plan-no-branch-protection
description: main is protected by an active ruleset since the repo went public on 2026-11-20; before that, private on GitHub Free, the ruleset was only a record. Auto-merge is still off
type: fact
source: gh api repos/izentenosmith/skills/rulesets, .github/rulesets/main.json, user 2026-11-20
verified: 2026-12-11
volatility: high
---

The user made the repo public on 2026-11-20. `gh api repos/izentenosmith/skills/rulesets` now
returns ruleset `main` (id 25805362) with `enforcement: active` on the default branch: pull request
required (0 approvals), five required status checks (skills, links and eval wiring; tests on
Python 3.13 and 3.14; eval controls; memory audit — the fifth was in `.github/rulesets/main.json`
but not live until the file was re-applied on 2026-11-21), no force push, no deletion, no bypass actors. So red CI now
blocks a merge, and a direct push to `main` is refused.

On 2026-12-11 the two Python jobs were renamed from "harness tests (python …)" to "tests (python …)"
when the harness folder was removed. A renamed required check never reports under its old name, so
every PR waits until the ruleset is re-applied. That was done on 2026-12-11, before #59 merged.

**Re-apply from the live ruleset, or check the file matches it first.** The live ruleset carries
fields GitHub adds that the file did not: `require_extra_approval_for_unattributed_changes: true` and
`required_reviewers: []` under `pull_request`. A `PUT` of a file without them could reset the first.
On 2026-12-11 the rename was applied by fetching the live ruleset, changing only the two check
names and sending that back; #62 then synced `.github/rulesets/main.json` to the live ruleset field
for field. Before the next `PUT --input .github/rulesets/main.json`, diff the file against
`gh api repos/izentenosmith/skills/rulesets/25805362` (name, target, enforcement, conditions,
bypass_actors, rules) and bring any new live field into the file first.

Still true: `allow_auto_merge` is `false` in the repo settings, so `gh pr merge --auto` fails;
merge by hand once the checks are green. The classic branch-protection endpoint
(`.../branches/main/protection`) returns 404 "Branch not protected": the ruleset is the protection.

**History:** until 2026-11-20 the repo was private on GitHub Free, where both endpoints returned
HTTP 403 and `.github/rulesets/main.json` was a record that nothing enforced. Anything written in
that period that says "check CI yourself before merging, nothing blocks it" is out of date.
