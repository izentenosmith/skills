# Self-Review — The Author's Checklist

> The reviewer is going to run an omission checklist on your change. Run it first. If you forgot
> something, the reviewer is likely to forget it too (BKS p.111), so this pass catches what review
> would miss as well as what it would find. See [theory.md](theory.md) for PP1, PP4 and PP15–PP17.
>
> **How to run it.** One item at a time. Take the item, sweep the **whole** diff for it, tick it or
> note what you found, then move to the next. Don't read the diff once trying to hold all twenty
> items in mind; one item across the whole change works better (BKS p.133–134). When an item turns
> up a new kind of problem, re-check the items you already ticked for the same kind.
>
> **Find, then fix.** Record what each item finds. Fix after the sweep, smallest change first, and
> show the list to the author before applying anything. A behaviour fix gets a red test first,
> through `tdd`.
>
> Each item is a true/false statement about the change. Tick it only when it is true.

Set up once:

```bash
for b in "origin/$(gh pr view --json baseRefName -q .baseRefName 2>/dev/null)" \
         "$(git symbolic-ref -q --short refs/remotes/origin/HEAD)" origin/main origin/master main master; do
  base=$(git merge-base "$b" HEAD 2>/dev/null) && break
done
echo "base: $b $base"; git diff --stat "$base"; git status --short
```

That is the PR's target branch when a PR exists, else the remote's default branch; name the branch
yourself if the PR will target another. `git diff "$base"` covers the commits and the uncommitted
edits. Untracked files show only in `git status`. An empty diff means the wrong base or nothing to
prepare: stop and say which.

---

## 1. Read it as a reviewer would

- [ ] **1. I read the whole diff once, top to bottom, outside my editor.** `git diff "$base"`
  in a terminal, or `git diff --word-diff` for prose. A different view makes your own errors stand
  out (BKS p.95). List every hunk that surprised you. Those go in the description's "careful eye"
  section, or get fixed.
- [ ] **2. Every hunk serves the claim.** For each hunk, name the acceptance criterion it serves.
  A hunk that serves none is Tangling: move it to its own commit or PR
  ([splitting.md](splitting.md)), or drop it (PP7, PP11).
- [ ] **3. Every acceptance criterion has a hunk.** A criterion with no implementation is Missing:
  finish it, or move it to Out of scope and say so in the description (PP7).

## 2. Debris

```bash
git diff -U0 "$base" | grep -nE '^\+.*(console\.(log|debug)|print\(|println!|dbg!|pdb\.set_trace|breakpoint\(\)|binding\.pry|debugger;|var_dump|\bdd\(|fmt\.Print)'
git diff -U0 "$base" | grep -nE '^\+.*(\.(only|skip)\(|\bfit\(|\bfdescribe\(|\bxit\(|@skip|@Ignore|@Disabled|t\.Skip|pytest\.mark\.(skip|xfail))'
git diff -U0 "$base" | grep -nE '^\+.*(TODO|FIXME|XXX|HACK)'
git diff -U0 "$base" | grep -nE '^\+.*(eslint-disable|noqa|nolint|@ts-ignore|# type: ignore|@SuppressWarnings|rubocop:disable)'
```

A match is a candidate, not a verdict. Some projects print on purpose.

- [ ] **4. No debug output.** No print, log-at-debug or breakpoint line added for your own
  debugging. Logging that belongs in production is deliberate, at the right level, and carries no
  secrets or personal data (PP17).
- [ ] **5. No commented-out or dead code.** Version control keeps the old version (CC p.318, C5).
  No unreachable branch, unused function, parameter or import that the change added or orphaned
  (CC p.323, G9; CC p.324, G12).
- [ ] **6. No stray files and no secrets.** `git diff --name-status "$base"`: no `.env`,
  scratch script, editor or OS file, local config, large binary, or file you don't recognise ("Oh,
  did I change that one?", BKS p.29). No key, token, password or connection string in the diff:
  look by file and line without printing the value, because a grep copies it into the log
  (peer-review's `scripts/secretscan.py` does this when that skill is installed).
  If one was ever committed on the branch, removing it isn't enough; it needs rotating, and the
  author decides how to purge history.
- [ ] **7. No focused, skipped or silenced checks.** No `.only`, `fit`, skip or ignore added to a
  test, and no lint or type suppression without a reason next to it. Turning off a failing check
  trades a green build for later debugging (CC p.320, G4; CC p.344, T4).
- [ ] **8. Every TODO references a ticket.** Or it goes (ECR; PP3, PP17).

## 3. Tests

- [ ] **9. Every new behaviour and every bug fix has a test that fails without the change.**
  Name the test per acceptance criterion. Prove the failure when you can: run the new tests
  against a scratch copy of the base, and record the command and the result. `git archive` leaves the
  repository alone; `git worktree add` would write to its shared git state.

  ```bash
  scratch=$(mktemp -d)
  git archive "$base" | tar -x -C "$scratch"
  cp path/to/new_test_file "$scratch"/path/to/    # the new or changed tests only
  (cd "$scratch" && <test command> path/to/new_test_file)   # expect a failure for the right reason
  ```

  Check that the test loaded the scratch copy: an editable install imports the original instead. Print the
  module's path (Python: `<module>.__file__`), and put the scratch source first on the path if it's wrong.

  A test that passes on the base doesn't capture the change. A test that fails only because it
  can't import or compile on the base proves nothing either. If you didn't run this, the
  description says "not run", not "tested" (PP8, PP16).

## 4. Omissions

These mirror the reviewer's omission list, lens J in
[peer-review's lenses.md](../peer-review/lenses.md#j--omissions), in the author's words. When the
two disagree, lens J is the reference.

- [ ] **10. No expected co-change is missing.** Run [the co-change check](#the-co-change-check)
  below. Each partner it lists is in the diff, or you can say why it doesn't need to change. A test
  file that usually changes with its code and didn't is the commonest one (XR p.50, p.184–186).
- [ ] **11. No clone twin was left behind.** Search for near-copies of each function you edited
  (`git grep -n '<a distinctive line from it>'`). Each got the same fix, or the difference is
  intended and named (XR p.107–108).
- [ ] **12. Every caller is updated.** For each changed signature, return shape, error, default or
  contract: `git grep` every call site, including scripts, jobs, other packages and tests.
- [ ] **13. Every new input is validated at the boundary, and every new call that can fail has an
  error path** that cleans up after itself.
- [ ] **14. A schema or semantics change has its migration, backfill and rollback story.** The
  rollback goes in the description.
- [ ] **15. Configuration exists in every environment.** New keys in the example env, the
  deployment manifests, the secrets store, and feature-flag defaults per environment.
- [ ] **16. Docs and user-facing text match.** README, API docs, changelog, help, error messages,
  translations.
- [ ] **17. The new failure mode is observable.** A log, metric or alert where an operator would
  need one; security events (denials, admin actions) logged.
- [ ] **18. Permissions are wired.** A new action is in the authorisation model; a new route is
  behind the auth middleware.
- [ ] **19. What the change made obsolete is gone, and the required bumps are made.** Old flags,
  config, docs and code removed or ticketed; version, build or changelog bumps the project
  requires (BKS p.63).
- [ ] **20. The un-happy siblings are handled.** A fix for one case of a pattern, and the other
  cases of the same pattern in the code you touched.

## 5. Run what CI runs

- [ ] **21. The checks CI runs pass locally, or are recorded as not run.** Build, tests, lint,
  type check, format. Record each command and its exact outcome for the description's "How to
  verify" section. Never write a result you didn't see (PP8). A flaky failure is re-run before it
  is called flaky, and named as flaky in the description.

## 6. Your own list

- [ ] **22. My personal list is clear.** Keep a short list of the mistakes reviewers keep finding in
  your changes. Start from the 2–5 you remember most recently, let it settle at 15–20 items, and
  retire an item after a few months with no catches (BKS p.94–95, p.111, p.135–137). Run it the
  same way, one item at a time. It belongs to you; it is never a measure of you (PP19).

---

## The co-change check

Files that usually change in the same commits as the ones you changed, and are absent from your
diff, are candidates for a forgotten change (XR p.184–186). If the code-xray skill is installed, run
its `xray.py pr --base <base>`. Otherwise save this script in a scratch directory and run it from the
repo. It counts the same way:

```python
# python3 -I cochange.py <base> ; reads the git repo in the current directory
import collections, fnmatch, subprocess, sys
SKIP = ["*.lock", "package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "go.sum", "*.min.*",
        "*.map", "vendor/*", "*/vendor/*", "node_modules/*", "*/node_modules/*", "dist/*",
        "build/*", "third_party/*", "*_pb2.py", "*_pb2_grpc.py", "*.pb.go", "*.generated.*",
        "*.g.dart", "*.designer.cs", "__snapshots__/*", "*/__snapshots__/*", "*.snap", "CHANGELOG*",
        "*.png", "*.jpg", "*.jpeg", "*.gif", "*.ico", "*.svg", "*.pdf", "*.woff", "*.woff2",
        "*.ttf", "*.zip"]
def git(*args):
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True,
                          check=True).stdout
def keep(names):
    return {f for f in names if f and not any(fnmatch.fnmatch(p, s) for s in SKIP for p in (f, f.split("/")[-1]))}
base = git("merge-base", sys.argv[1], "HEAD").strip()          # history stops here: the branch's own commits don't count
changed = keep(git("diff", "--name-only", "--no-renames", base).splitlines())       # uncommitted edits included
present = set(git("ls-tree", "-r", "--full-tree", "--name-only", "HEAD").splitlines())
since = int(git("log", "-1", "--format=%ct", base)) - 365.28 * 86400
revs, shared, commits = collections.Counter(), collections.Counter(), 0
for block in git("log", "--no-merges", "--no-renames", "--format=tformat:@@%at", "--name-only", base).split("@@")[1:]:
    at, *names = block.split("\n")
    files = keep(names)
    if int(at) < since or not 1 <= len(files) <= 50:           # outside 12 months, or a mass commit
        continue
    commits += 1
    revs.update(files)
    shared.update((a, b) for a in files & changed for b in files - changed)
print(f"{commits} commits in the 12 months before {base[:8]}" + (" (under 150: weak evidence)" if commits < 150 else ""))
for (a, b), n in sorted(shared.items(), key=lambda kv: -kv[1]):
    degree = n / ((revs[a] + revs[b]) / 2)
    if b in present and n >= 20 and degree >= 0.8:
        print(f"{a} -> {b}: {n} of {revs[a]} commits, degree {degree:.0%}")
```

Each line reads "changed file -> absent partner: shared commits of the changed file's commits",
then the degree: shared commits over the average of the two files' commit counts. It reads the 12
months of history before the branch point, so your own commits don't count. It skips merges and
commits over 50 files, because a reformat co-changes everything with everything, and it drops
partners that no longer exist.

**Reading the result.**

- **It lists a partner only at 20 or more shared commits and a degree of 80% or more**, which is a
  strong expectation. Either the partner is in the change, or the description says why it doesn't
  need to change. Readiness mode treats a missing one as a `major` gap.
- **Expected coupling** (a module and its test) that is absent is the most useful hit, because it
  usually means the test wasn't updated (XR p.50).
- **Lockfiles, changelogs and generated files** are left out. Check a required bump with item 19.
- **Thin history** (under a few weeks of activity, or under about 150 commits) makes the numbers
  meaningless. Say the check was skipped and why (XR p.191).
- An override is fine. If the coupling is one you are deliberately breaking, say so in the
  description (XR p.186).
