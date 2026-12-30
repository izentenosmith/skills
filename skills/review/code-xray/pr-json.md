# The `pr` JSON — The Contract

> Read this when you consume or check the file `xray.py pr --json <path>` writes. The Markdown the same
> command prints needs none of it.

---

`pr --json <path>` writes the analysis below, for a tool or a later review step to read without a
model. A nonzero exit means no signals.

**What the JSON holds.** These keys are the contract. They match `analyse_pr` in the script.

**`meta`**, one object:

- `tool` (`"code-xray"`), `version` (1), `repo`, `base` (the merge-base sha), `head`.
- `window_months`, `commits_in_window`, `commits_total` (all history after cleaning),
  `mass_commits_dropped`, `max_files`, `authors_in_window`.
- `excluded_from_diff`: changed paths left out as lockfile, vendored or generated.
- `names`: true when real names are shown, false under `--no-names`.
- `author`: the change's author, pseudonymised under `--no-names`.
- `thresholds`: `{min_shared, warn_degree, active_days}`.
- `caveats`: strings. `thin history: …` when the window has under 150 commits; `one author in the
  window …`.
- `note`: the people rule.

**`changed[]`**, one per changed file not excluded:

- `file`, `status` (`A`, `M`, `D`, or `T` for a type change; renames show as `D` + `A`).
- `revisions` (window commits at the merge-base), `hotspot_rank` (int or null), `hotspot`, `rising`.
- `loc`, `complexity`, `complexity_base`, `complexity_branch_min`, `complexity_growth` (a fraction,
  or null). These five are absent for a deleted file, and `loc`/`complexity` are null for a binary
  one.
- `age_days`: days since the last change before the merge-base, null for a new file.
- `knowledge`: `{main_developer, main_share, main_active, authors, fragmentation}`, or null for a
  new file or one with no history. When it is present, `author_familiar` (bool) is too.
- `functions`: only for a modified code file with 3 or more window commits. Up to 5
  `{function, commits}` for the functions the diff touches, by git hunk context.

**`missing_cochanges[]`**: `{file, partner, shared, degree}`. The partner exists at the head, is
absent from the change, and has ≥ `min_shared` shared window commits and degree ≥ `warn_degree`.

**`clone_twins[]`**: `{file, twin, similarity, twin_changed}`. Line-set Jaccard ≥ 0.5 against a
coupling partner or a same-named file. A pair where both changed appears once from each side.

**`reviewers[]`**: `{name, files, weight}`. Active authors other than the change's author who know
the touched files. `weight` is the summed added-line share and only orders the list. Never show it
as a score.

**`signals[]`**: `{file, kind, weight, detail}`, where `detail` is a ready-to-quote sentence.

| `kind` | `weight` | Fires when |
|---|---|---|
| `hotspot` | high | the file is in the top 10% of ranked files (1–10) with ≥ 3 window commits |
| `rising` | medium | ≥ 3 commits and ≥ 10 places up on two months earlier (or newly in the top 10) |
| `complexity-growth` | high on a hotspot, else medium | head complexity > 10% and ≥ 4 above the branch minimum; merge-base version ≥ 20 lines; code file |
| `stable-code` | medium | a modified file unchanged for ≥ 365 days before the merge-base |
| `knowledge-loss` | high | the main developer (≥ 50% of added lines) has no commit within `active_days` |
| `unfamiliar` | medium | the author never committed to the file, which has ≥ 3 authors |
| `hot-function` | medium | a touched function changed in ≥ 3 and ≥ 25% of the file's window commits |
| `missing-cochange` | high | one per `missing_cochanges` entry |
| `clone-twin` | high when the twin is absent, low when both changed | one per `clone_twins` entry |

**How a reader weighs them.**

- `high` can change a decision: a question, a finding candidate, or Deep depth.
- `medium` changes where to read slowly and whom to ask.
- `low` is context.
- Any `thin history` caveat lowers every signal one step. Nothing from history alone becomes a
  finding then. A `one author` caveat voids `knowledge-loss`, `unfamiliar` and `reviewers`.
- Every signal is a pointer to settle from the code (X4). Where each kind goes is
  in [report.md](report.md#what-each-signal-becomes).
