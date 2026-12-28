# Changelog

Every notable change to this repository is recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Each release is a git tag `vX.Y.Z` on
`main`; see [How to pin an install](README.md#pinning-a-version) and
[how a release is cut](.github/RELEASING.md).

## What the version number means

One version covers the whole repository: every skill and the evals.

- **Major** — something an existing install or a later stage stops understanding:
  - a skill renamed or removed (`npx skills add … --skill <name>` stops finding it);
  - a changed output format or grammar that a later stage parses, such as the
    brief's sections and criterion → test mapping, the ledger grammar in `ledger-format.md`, or a
    report's file name or required headings;
  - a removed install path (an install command, or a folder layout the README tells you to copy).
- **Minor** — something new that leaves the existing behaviour working: a new skill, a new eval, a
  new mode of an existing skill.
- **Patch** — wording, fixes to a skill's instructions that don't change what it writes, grader
  and checker fixes, documentation.

## [Unreleased]

### Changed

- **architect-deep-dive asks fewer questions.** A choice that is cheap to undo and has one clear answer
  now goes out in the round's **[Defaults]** block, numbered, with its alternative: in force unless you
  object. Scope, data, contracts, visible behaviour, money and security are always questions, and a
  default nobody has replied to is not recorded as decided. In sub-sessions the defaults go into the
  brief's approval packet. Over five months the owner answered about 540 rounds with "follow Architect's
  Recommendation", 516 of them with nothing else. Eval 87 grades it: 9/9 in three runs, against
  5/9 for the text before.
- **peer-review has a second-round mode** ([rounds.md](skills/review/peer-review/rounds.md)) for "review
  all the open PRs again": the same table every round, with what blocks each PR and what changed;
  only PRs that moved are read again, and an author's "fixed" is checked. The owner asked for this six
  times in three weeks and dropped the skill for the built-in review. Eval 88 grades it: 14/14,
  14/14 and 13/14, against 11/14 for the text before.
- **incident-fix, hotfix and peer-review descriptions** cover requests that ran no skill: "check what
  failed in production", "I want to roll back to…" and a bare "review the PR <link>". Five trigger
  cases from those sessions, marked `observed`, are in `evals/trigger/cases.json`: 9 of 15 runs
  picked the right skill before, every run after. One hotfix case now sometimes goes to incident-fix (see
  `evals/trigger/README.md`).
- **nexus keeps the decisions register to your own words.** What it settles itself is an `N-n` in a
  new `answers.md`, never a `DEC-n`, and it can't approve a brief, waive a finding or loosen a check,
  whatever an older entry did; an approval with no words of yours comes back to you to confirm. When
  the last session a ruling bound is archived, the ruling moves word for word to
  `decisions-closed.md`, its heading stays, and the seal covers both files.
- **nexus saves what an increment learned where every later session finds it.** Sessions report
  `Learned:` lines when they finish; the nexus sifts them as it archives each one, and drafts the
  keepers in the repo's `.memory/` for your go when the increment closes, or at once for a trap that
  can stop other sessions' work. The closing reply ends with a hand-over: what was saved, what
  wasn't, and what the next nexus reads. Eval 85 grades it.
- **nexus tells you only what you can act on, and the status when you ask.** The digest every turn
  is gone. A turn with nothing new is one line; one that needs you lists the decisions, merges,
  risks and checks that are yours, in under 600 words; "where do things stand" gets the percentage,
  what landed, runs, waits and can start now, in under 250. What it settled on its own is kept in
  `status.md` until you have been told. The `Register:` line now comes last, on turns that reseal
  the register and on every status. Evals 83 and 84 grade the replies.
- **The 21 networking, security, review and database skills reworked** after a review with
  skill-creator and Snyk's published audits rated all of them below 8 of 10. The owner directed it on
  2026-12-22 as an exception to [SCOPE.md](SCOPE.md): most changes start from that review, not from a
  failure in a real session. Re-scored in iterations 86 and 87
  (92 runs, $112.07): every check passes except one in one pr-prep run, but on outcome only four of
  the 30 evals show a gain over no skill. An independent re-rating on 2026-12-25 put the 21 between 6
  and 8 out of 10. The defects it reproduced were then fixed, after those runs, so the recorded scores
  predate these fixes:
  - **Searches that missed plain cases.** Secret searches in appsec, hardening and netaudit missed
    `STRIPE_SECRET_KEY`, RADIUS and TACACS+ keys, `administrator_login_password` and passwords in URLs;
    peer-review's `secretscan.py` missed Stripe, Google, npm, GitLab, OpenAI and Anthropic keys and JWTs.
    Also fixed: hardening's Kubernetes, Azure, GCP and OCI checks, netaudit's any-any, DNS and probe checks,
    dbaudit's bracketed SQL Server types, and concurrency-review's trigger table.
    `evals/tests/test_signals.py` runs the documented commands on samples.
  - **code-xray's `xray.py`** left uncommitted edits out of `pr`, and printed nothing useful from a subfolder.
  - **test-review and pr-prep** make sure a probe ran the scratch copy, not an editable install's original.
  - **peer-review** reads a PR given by number from its own head, not from whatever is checked out.
  - **Smaller corrections:** SQLite 3.53 can add a `CHECK`; draw.io's single bar is `ERone`; a password that is
    the only factor needs 15 characters; dbaudit's gate says what unknown usage means.
  - **Database:** a change that leaves the model as it is (an index, a trigger fix, a missing
    constraint) goes finding → one-page proposal → acceptance → dbbuild, without a design or
    diagrams. dbdesign answers a one-table question in chat, dbaudit writes one report for a small
    database, and dbbuild may test its scripts in a disposable engine, never on a real database.
    New: a table of what differs on SQLite, SQL Server, MySQL and Oracle, online-change forms per
    engine, cache-aside in dbarchitect. Seven copies of `theory.md` and `er-modeling.md` are gone
    from skills that barely read them.
  - **Networking:** `netgraph.py` measures a critical pair along its route tables, so a firewall
    every route passes through is reported as a single point of failure. A route with no
    `attrs.prefix` still loads and is listed as unknown. `attrs.shared_config` marks a pair that
    shares a configuration but not its fate. `check-diagrams` checks every node, line end, flow arrow
    and deny badge, so diagrams that passed before may now fail.
  - **Security:** rubrics are v1.1, with one owner and severity for a defect that fits two domains and
    one way to count objects, so scores aren't comparable with v1.0. appsec's checklists moved to
    `checklists.md`. hardening reads scanner reports instead of running the scanners, and no longer
    asks for calendar password rotation.
  - **Review:** peer-review, test-review and concurrency-review work in one pass by default and
    delegate only when it pays. All of them pick the base from the PR or the default branch.
    peer-review and pr-prep fit the size budget, so their allowances are gone.

- **devils-advocate no longer delegates by default.** It reads a small diff itself, hands one it
  built in the same session to one fresh delegate, and fans out when the diff is larger or
  the change is security-triggered; the three-delegate minimum is gone. In 18 stored runs of
  evals 4 and 69 on small fixtures, the 12 that delegated cost $0.87 and took 173 s on average,
  against $0.58 and 110 s for the 6 that didn't, with 141/141 and 68/69 assertions passed. That is
  a comparison of stored runs, not a controlled test, and neither eval covers a multi-module diff
  or a session tearing down its own work. Evals 4, 68 and 69 re-run on the new text (iteration 85):
  1.00 in all nine runs, none with a delegate, at about the same total cost ($5.42 against $5.25).
  The change starts from eval evidence, not a failure in a real session; the owner accepted that as
  an exception to [SCOPE.md](SCOPE.md) on 2026-12-22.

### Removed

- **Breaking for clone users: the `harness/` folder is gone**, by the owner's decision: it ran the
  skills through headless `claude -p` and duplicated what the skills already do, at a maintenance
  cost. `python3 harness/loop.py`, `pipeline.py`, `fix.py`, `incident.py`, `postmortem.py`,
  `dbreview.py`, `dbworkflow.py`, `netreview.py`, `networkflow.py` and `prreview.py` no longer
  exist; run the skills themselves, in the order their family README gives. Installed skills are
  unaffected: no install path ever shipped `harness/`, and every skill already carried the scripts
  it runs. Major under the rules above (a removed command the README told you to run). See
  [.out-of-scope/harness.md](.out-of-scope/harness.md).
- **Eval 15** (`harness/loop.py` end to end), its grader, its controls (`evals/controls/eval15.py`)
  and its CI step. `aggregate.py` now leaves out an eval folder whose eval is no longer in
  `evals.json`; the benchmark was re-recorded from the same iterations and only eval 15's rows moved.
- **Skill text that offered the harness**: architect-deep-dive's `pipeline.py` handoff, the
  "Under the PR harness" sections of the review skills, and the coordinator notes in the database,
  networking and operations skills and READMEs. What each skill does on its own is unchanged.

### Fixed

- **Commands that never worked in five container and infrastructure skills** (container-debug,
  container-hardening, dockerfile, terraform, pipelines). `\|` copied from a markdown table is a
  literal pipe to `grep -E` and `rg`, so those searches matched nothing; the commands are now in code
  blocks beside their tables. Running each one against a line it should match and one it should not
  also fixed a quoted `*.{java,…}` include, an `awk` and a `paste` that fail on macOS, searches of
  `k8s/` and `scripts/` with no `-r`, and filters that matched the file name instead of the line.
  In zsh, `$CI` holding several files was read as one name and an unmatched glob aborted the command;
  both signal files now set the shell options first. container-hardening's image and port patterns
  no longer use `\s` inside brackets (it missed `postgres`) or `\d`, which GNU `grep -E` lacks.
- **Commands in those skills that never worked.** `\|` copied from a markdown table matches nothing
  under `grep -E`; the affected commands are now in code blocks and were run against sample files.
  `git diff @{upstream}...HEAD` was empty on a pushed branch, so a review could see no change.
- **Secrets no longer reach the transcript.** Searches print the file, line and kind only; peer-review
  ships `scripts/secretscan.py` for it. netaudit no longer tells the agent to use a redactor that
  never existed.
- **`now()` as a column default doesn't rewrite a PostgreSQL table;** dbpropose said it did.
- **Graders that failed good runs** (evals 16, 17, 19, 20, 30–32, 39, 41–43, 45, 52, 53, 77–79) read the meaning, not one
  phrasing. Evals 17 and 18 now name the files they grade. See
  [evals/README.md](evals/README.md#checks-widened-on-2026-12-22).
- **Eval 3's fixture covers the refactoring it grades.** `evals/fixtures/refactor/tests/test_booking.py`
  gains a test passing every config key as a string, so the duplicated coercion branch is exercised.
  Before, refactor-review's Rule 2 (no refactoring without a covering test) correctly made runs hand
  the duplication on, and eval 3 scored that as a capability failure (0.83 in iteration 83).
  Re-run on the new fixture (iteration 84): 1.00 in all three runs, against 0.75 without the skill.
- **nexus no longer deletes a worktree's ignored files unchecked** (Snyk E004 on skills.sh). Cleanup
  lists ignored files first; only regenerable output (dependency folders, build output, caches) may
  go with the worktree, and anything else, such as an env file, a key or a local database, keeps it
  until the user says. A CI log's counts now stand only beside nexus's own integrated run (W011).
- **architect-deep-dive records an ADR-settled answer** in the design file's Decisions (eval 74's
  iteration-57 miss), and **agent-brief names the existing test suite as prior art** despite its
  no-file-paths rule (the clash behind a reverted cut on eval 1).
- **architect-deep-dive keeps the four question headings on a binary question.** "Scale the format
  to the question" let a two-option question drop **[Options]** (eval 74, 1 of 3 runs in iteration
  82, with and without the word cuts); a question an ADR answers is now inferred, not asked.
- **refactor-review's response template carries each noted smell's `Promote if:`** (eval 66 missed
  it in 2 of 3 runs), and its checkpoint no longer pushes to the stash list every worktree and
  session share: `git stash create` records the tree by sha instead.
- **Three grader false negatives**, each re-graded against every stored run of its eval with only
  with-skill runs flipping, fail to pass, and the controls holding: eval 81 now reads a letter
  mapping written inline after a label (`Letter mapping: **A = …, B = …**`); eval 74 no longer
  reads "only the cutoff window" as a venue override for a question about how violations reach the
  caller (iterations 82 and 83, four runs); eval 66 accepts "Fix it when" beside a noted smell as
  its promotion condition (iterations 58, 82 and 83, one run each).

### Changed

- **The shared checkers have skill-owned sources** (`skills/shared.json`): the ledger grammar
  (`ledger-format.md`) and `scripts/ledger.py` in refactor-review, which opens the ledger;
  `scripts/redgreen.py` in tdd; `scripts/brief.py` in agent-brief, which writes the brief. Copies
  stay byte-identical to their source; the text changed only where it named the harness.
- **Every eval stages its skill alone.** `run.py` no longer stages a skill beside `harness/` and its
  sibling skills; every with-skill run sees only the skill's own folder, as a single-skill install
  does, and records `staging: standalone`. Scores recorded the old way (`staging: harness`) keep a
  checkable hash and are counted in one `check_repo.py` warning until re-run.
- **The tests of the skills' scripts** (ledger, redgreen, brief, memlint, netgraph) moved from
  `harness/tests/` to `evals/tests/`, and CI's "harness tests (python 3.13/3.14)" jobs are now
  "tests (python 3.13/3.14)", running all of `evals/tests/`. `.github/rulesets/main.json` names the
  new checks; the live ruleset must be re-applied before a pull request can merge.
- **tdd and architect-deep-dive fit the SKILL.md body budget** (3,607 and 3,699 words, from 3,884
  and 4,078) by dropping text duplicated within each skill, and leave `budget.py`'s allowlist.

### Added

- **the-council, in the operations family** (minor: a new skill; first added as a one-skill `decisions` family, then moved into operations). It convenes four
  subagents with fixed thinking styles (Skeptic, First Principles Thinker, Outsider, Pragmatist)
  on a decision, runs an anonymized peer review in which each ends with a `FINAL RANKING`, tallies
  an average rank per member, and has a fresh chairman write a verdict in five fixed sections; the
  transcript is written outside the repo. Nine subagent runs a council; a one-fact question is
  answered directly. It runs on Claude Code's Agent tool, Codex subagents or `codex exec`, and in a
  labelled reduced form without subagents. In the `builder` and `reviewer` bundles, both plugin
  manifests and the registry; six trigger cases (176 train, 88 held out, seed 20261211).
- **A fourth plugin command, `/izentenosmith-skills:council`**, which hands its arguments to
  the-council and runs only when typed.
- **Codex install lines**: README's *Install for Codex* gathers the plugin route and
  `npx skills add … -a codex` for every bundle, the-council alone and everything; `bundles.py`
  checks the Codex bundle lines against `skills/bundles.json` as it does the `### Bundles` lines.
- **Two evals for the-council (81–82)** on one fixture, a queue-migration decision doc: 81 convenes
  the council and grades the report, the transcript it writes outside the repo (read back from the
  run's `Write` call when its temp directory is gone) and the dispatches read from the run's stream
  transcript (nine subagents, each stage in one batch, review prompts by letter only, the verdict
  the chairman's verbatim); 82 asks a one-fact question and grades the direct answer and the
  skipped council. Their controls separate, on synthetic stream transcripts. Not run yet.
- **A size budget for every SKILL.md body**: 375 lines and 3,700 words (frontmatter excluded,
  reference files not counted), checked by `check_repo.py` through `.github/scripts/budget.py`.
  peer-review, pr-prep, architect-deep-dive, dockerfile and tdd are over it and have dated
  allowances that end 2027-02-28.
- **[SCOPE.md](SCOPE.md)** sets what gets in: a failure seen in a real session, and no new skill
  where existing ones compose. **[.out-of-scope/](.out-of-scope/README.md)** records the ideas
  taken out and why.
- **A deterministic routing check in CI** (`.github/scripts/routing.py`, stdlib BM25 with a Porter
  stemmer, no model): every should-trigger case in `evals/trigger/cases.json` must rank its skill
  within the top 6 of 43, no near-miss may rank the skill under test first, and no two descriptions
  may pass TF-IDF cosine 0.40. Twelve current misses are listed as known failures that may only
  shrink. `--report` prints the distributions the thresholds come from.
- **Trigger cases for the 18 skills that had none**, three should-trigger and three near-miss each,
  so all 43 skills are covered: 258 cases, 172 train and 86 held out (seed 20261124).
- **Five outcome evals (76–80)** for the skills whose baselines most often already succeed, each a
  real trap a no-skill run plausibly misses and graded on the outcome: hotfix (a changelog-guided
  revert that locks out accounts stored with capitals), appsec (four Critical defects only an
  endpoint inventory and source-to-sink tracing reach, beside two safe decoys), hardening (an
  "already hardened" PCI host open to password SSH over IPv6), threatmodel (a support path that
  writes the payout account and skips the 72-hour hold, behind a SIM-swap decoy) and pipelines (a
  `workflow_run` deploy that extracts a fork-built artifact over its own checkout). Their controls
  separate. Run three times each against a no-skill baseline (iteration 81, $17.41): appsec and
  hardening show an outcome gain of +0.10; hotfix, threatmodel and pipelines don't, since their
  baselines also scored 1.00 on capability.
- **A `## When NOT to use` section in every SKILL.md**, first in the body: 2–5 one-line bullets
  naming the neighbouring skill to use instead. `check_repo.py` checks its position, length and
  that every skill it names exists.
- **Codex plugin manifest**: Codex installs the same `izentenosmith-skills` plugin from
  `.agents/plugins/marketplace.json` and `skills/.codex-plugin/plugin.json`; CI checks both
  manifests' versions and family lists (`.github/scripts/plugins.py`).
- **Three plugin commands**, `/izentenosmith-skills:develop`, `:review-pr` and `:audit`, which route
  to the development pipeline, `peer-review` and the audit skills and run only when typed.
- **`skills/shared.json` records in `_why` why each shared file is copied** rather than pointed at:
  every copy is read by a skill that can be installed alone. `sync_shared.py --check` fails on a
  source with no reason.

### Changed

- **Skill descriptions are capped at 500 characters**, checked in CI for every family
  (`authoring.DESCRIPTION_BUDGET`, measured on the parsed YAML value). The 30 descriptions over it
  were rewritten to open with a verb and keep one trigger per mode and their routing to
  neighbouring skills: 31,263 → 19,873 characters across the 43 skills (average 727 → 462).
  On the trigger eval (Opus, 450 runs each side) no skill lost a hit or gained a false trigger:
  should-trigger 219/225 → 223/225, false triggers 0/225 both times.
- **The eval benchmark leads with the outcome gain**: capability with the skill minus capability
  without it, in `benchmark.md`, `benchmark.json` and `scores.json` (`cap_base`, `outcome_gain`).
  Delta becomes the secondary, instruction-following column. Evals whose baseline already passes
  every capability assertion are flagged "baseline already succeeds" (58 of 80 with evals 76–80), since
  on outcome they can only catch a regression. The earlier rows are unchanged; with evals 76–80 the
  outcome gain is +0.12 (1.00 vs 0.88) and the instruction-following gain +0.47 (0.98 vs 0.51).

## [1.0.0] - 2026-11-21

The first tagged release: what had built up on `main` since the repo started in June 2026.

### Added

- **Forty-three skills in nine families**, each a self-contained folder with a `SKILL.md`, its
  reference docs and any checker it runs:
  - **development** — the seven-stage pipeline `architect-deep-dive` → `agent-brief` →
    `acceptance-tests` → `tdd` → `refactor-review` → `devils-advocate` → `tyr-verdict`, and
    `nexus` to coordinate several pipelines at once. The brief and the ledger have a fixed grammar,
    checked by the bundled `brief.py`, `ledger.py` and `redgreen.py`.
  - **containers** — `dockerfile`, `docker-compose`, `container-hardening`, `container-debug`,
    `docker-swarm`.
  - **operations** — `hotfix`, `incident-fix`, `post-mortem`, `release-notes`, `ticket`,
    `backlog`.
  - **database** — `dbarchitect`, `dbaudit`, `dbdesign`, `dbdiagram`, `dbpropose`, `dbbuild`,
    `dbquery`.
  - **networking** — `netaudit`, `netdesign`, `netdiagram`, `netpropose`, `netblueprint`.
  - **infrastructure** — `terraform`, `pipelines` (review, design and propose modes).
  - **security** — `threatmodel`, `appsec`, `hardening` (review, design and propose modes).
  - **review** — `pr-prep`, `code-xray`, `peer-review`, `test-review`, `concurrency-review`,
    `review-retro`.
  - **memory** — `repo-memory` (install, capture, dream and audit modes).
- **The harness** (`harness/`, since removed), the skills' rules run as code through headless
  `claude -p`: `pipeline.py` and `loop.py` for the development pipeline and its closing loop,
  `fix.py` (bug → pull request), `postmortem.py`, `dbworkflow.py` / `dbreview.py`,
  `networkflow.py` / `netreview.py`, and `prreview.py` (one pull request through every review
  skill). It needs a clone; `npx skills add` installs skills only.
- **The evals** ([`evals/`](evals/README.md)): 64 evals (0–63) with seeded fixtures, capability
  and delta assertions, controls that must separate, and the recorded benchmark in
  [`evals/benchmark.md`](evals/benchmark.md). Eval 59 is held out as a test set.
- **CI** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)), calling no model: skill
  frontmatter, no symlinks under `skills/`, shared copies in sync with their sources, every
  relative link, eval wiring and eval health, `actionlint`, a `.memory/` audit, the harness tests on
  Python 3.13 and 3.14, and every eval control. `main` is protected by a ruleset that requires a
  pull request with the four CI checks green.
- **Install by name** with the `skills` CLI (`npx skills add izentenosmith/skills --skill <name>`),
  or by copying a skill folder.
- **Install as a Claude Code plugin**: `.claude-plugin/` makes the repo a marketplace,
  `izentenosmith`, offering every skill as one plugin, `izentenosmith-skills`, at version 1.0.0. The plugin is
  `skills/` alone; `harness/` and `evals/` are not installed
  (`claude plugin marketplace add izentenosmith/skills`, then
  `claude plugin install izentenosmith-skills@izentenosmith`). `check_repo.py` fails when the
  plugin's version differs from the top release here, when its family list misses a family, or when
  its source widens past `skills/`.

[Unreleased]: https://github.com/izentenosmith/skills/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/izentenosmith/skills/releases/tag/v1.0.0
