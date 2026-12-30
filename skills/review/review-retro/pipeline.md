# When a pipeline calls this skill

Nothing in [SKILL.md](SKILL.md) needs more than the review evidence and the commands in
[Inputs](SKILL.md#inputs-the-review-evidence-on-hand). A review pipeline can still run PR-record mode for
you, after a review and again after merge, and save you the gathering and the arithmetic. Such a caller typically hands you the review files, the PR's
thread already fetched, earlier PR records for recurrence, and a **metrics table it computed in
code**. The pipeline then owns the arithmetic and the files, and the skill owns the reading.

**A metrics table that arrives computed is final.** Paste it unchanged under `## Metrics`. Don't
recompute, round or edit it. If a number looks wrong, add a note below the table.

**If it asks for structured fields, return these:**

- `summary_md`: the PR record, following [record-template.md](record-template.md), with the
  caller's metrics table under `## Metrics`.
- `decisions[]`: each with `decision`, `reason`, and `where` (a comment URL, a report section, or a
  `file:line`).
- `knowledge_to_code[]`: each with `answer` (what the thread explained, in one or two sentences),
  `target_file` (the file, plus the symbol or line where it belongs), and `source` (where in the
  thread it was said).
- `deferred_without_issue[]`: each with `finding_id`, and `why` it needs an issue.
- `checklist_candidates[]`: each with `defect_class`, `evidence_ids`, and `item_text` (one
  true/false checklist statement). Evidence ids carry their PR (`482:PR-3`), so a reader sees whether
  the class spans PRs. From a single PR with no earlier records, return a class only when it recurs
  3 or more times in this PR.
- `rule_proposals[]`: each with `target_file` (such as `CLAUDE.md` or `src/billing/AGENTS.md`),
  `proposed_text`, `evidence_ids`, and `rationale`. Start the rationale with `weakens review:` when
  the rule stops something from being checked.

**Skip:** computing or changing the metrics; writing the proposals file (the caller writes the
candidates and rule proposals and applies none of them); applying, committing or posting anything;
opening issues; the retro report and the handoff. Proposals stay out of `summary_md`.
