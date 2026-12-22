# Detection Signals — Reproducible Grep Appendix

> Copy-pasteable commands for the rubric's anti-patterns, each with its **confidence tag**
> (✅ decidable / ⚠️ proxy / 🔬 needs-data — see `scoring.md`). Run from the repo root.
> A match is a **candidate**: read the job in context. YAML nesting, `extends:`/anchors, reusable
> workflows and templates mean a line's effect depends on where it's included.
>
> Prefer parsers when present: `actionlint`, `zizmor` (GitHub Actions security), `glab ci lint`,
> `checkov -d . --framework github_actions,gitlab_ci,azure_pipelines`, `shellcheck` on extracted
> scripts, `gitleaks detect`. Grep is the fallback and the triage scan.
>
> A command that contains a `|` is in the code block under its table, so it copies as it runs. The
> comment above it gives the name, the confidence tag and what to check.

## Contents

- [Platform translation](#platform-translation)
- [Inventory](#inventory)
- [flow](#flow)
- [feedback](#feedback)
- [release](#release)
- [security](#security)
- [environments](#environments)
- [infrastructure](#infrastructure)

## Platform translation

Signals are written for GitHub Actions (GHA) and GitLab CI. The anti-pattern holds elsewhere; the
signal moves.

| Concern | GitHub Actions | GitLab CI | Azure Pipelines | Jenkins | CircleCI |
|---|---|---|---|---|---|
| Files | `.github/workflows/*.yml` | `.gitlab-ci.yml`, `include:` | `azure-pipelines*.yml`, `templates/` | `Jenkinsfile`, shared libraries | `.circleci/config.yml` |
| Stage dependency | `needs:` | `needs:` / `stages:` order | `dependsOn:` | `stage` order | `requires:` |
| Ignore failure | `continue-on-error: true` | `allow_failure: true` | `continueOnError: true` | `catchError`, `returnStatus: true` | `when: always` on next step |
| Retry | `nick-fields/retry`, rerun | `retry:` | `retryCountOnTaskFailure:` | `retry(n)` | `max_auto_reruns` |
| Manual gate | `environment:` with reviewers (UI 🔬) | `when: manual`, protected env | `environment:` approvals (UI 🔬), `ManualValidation@` | `input` | `type: approval` |
| Federated identity | `permissions: id-token: write` + `aws-actions/configure-aws-credentials` with `role-to-assume` / `azure/login` with `client-id` | `id_tokens:` | workload identity federation service connection | plugin-dependent | `oidc` contexts |
| Third-party code | `uses: owner/repo@ref` | `include: remote/project`, `image:` | `resources.repositories`, tasks | plugins, `@Library('x@ref')` | `orbs:` |
| Untrusted trigger | `pull_request_target`, `workflow_run`, `issue_comment` | fork MR pipelines in parent project | PR builds from forks with secrets enabled | multibranch fork PRs | forked builds with secrets |
| Schedule | `on: schedule: cron` | pipeline schedules (UI 🔬), `rules: if $CI_PIPELINE_SOURCE == "schedule"` | `schedules:` | `cron` trigger | `triggers: schedule` |

Set `CI` to the pipeline files first, in the same shell as the commands that use it. The first line
makes zsh behave like bash: without it zsh reads `$CI` as one file name, and a glob that matches
nothing aborts the command.

```bash
[ -z "$ZSH_VERSION" ] || setopt sh_word_split no_nomatch
CI=$(find .github/workflows .circleci -name '*.y*ml' 2>/dev/null; find . -maxdepth 1 \( -name '.gitlab-ci.yml' -o -name 'azure-pipelines*.yml' -o -name 'Jenkinsfile' -o -name 'bitbucket-pipelines.yml' \) 2>/dev/null)
[ -n "$CI" ] || echo "no pipeline files found — stop here: grep with an empty \$CI reads stdin and hangs"
```

Add shared template directories (`templates/`, `.gitlab/ci/`, `vars/` for Jenkins libraries) to `CI`
when the repo has them.

## Inventory

| What | Command |
|---|---|
| Jobs per file | `grep -cE '^  [a-zA-Z0-9_-]+:\s*$' .github/workflows/*.y*ml` |

```bash
# Pipelines and triggers
grep -nE '^on:|^\s+(push|pull_request|pull_request_target|workflow_run|workflow_dispatch|schedule|release|issue_comment):' .github/workflows/*.y*ml
# Shared templates
grep -nE 'uses:\s*\./\.github/workflows/|uses:\s*[^/]+/[^/]+/\.github/workflows/|^include:|template:|@Library' $CI
# Environments
grep -nE 'environment:\s*\S+|name:\s*(dev|test|qa|staging|stage|prod|production)' $CI
# Secrets referenced
grep -ohE 'secrets\.[A-Z0-9_]+|\$[A-Z][A-Z0-9_]{3,}' $CI | sort | uniq -c | sort -rn
```

## flow

| Anti-pattern | Command | Conf. |
|---|---|---|
| Schedule-only stages | `grep -nB2 -A2 'schedule:' $CI` — jobs/workflows with no push/PR trigger | ✅ |

```bash
# Build inside deploy jobs ✅: then check whether the enclosing job is a deploy job
grep -nE 'docker (build|buildx build)|npm run build|mvn .*package|gradle .*build|go build|dotnet publish' $CI
# Environment-specific build ✅
grep -nE -- '--build-arg\s+(ENV|ENVIRONMENT|STAGE)=|build:(prod|staging|dev)|-P(prod|staging)|NODE_ENV=production .*build' $CI package.json
# Mutable image tags ✅: in push/deploy steps
grep -nE ':(latest|main|master|develop|\$\{?\{?\s*github\.ref_name)' $CI
# Deploy by tag not digest ⚠️
grep -rnE 'kubectl set image|helm upgrade|image:' $CI k8s/ helm/ deploy/ 2>/dev/null | grep -v '@sha256:'
# Long inline scripts ⚠️
awk '/run: \|/{f=1;n=0;next} f&&/^      /{n++} f&&!/^      /{if(n>15)print FILENAME": "n" lines";f=0}' .github/workflows/*.y*ml
# Copy-pasted jobs ⚠️: macOS `md5 -q`; on Linux `md5sum`
for f in .github/workflows/*.y*ml; do md5 -q <(grep -vE 'name:|environment:' $f); done | sort | uniq -d
# No dependency cache ✅: absence is the finding
grep -nE 'actions/cache|cache:\s*(npm|pip|yarn|pnpm|gradle|maven)|cache:\s*$|--mount=type=cache' $CI
```

## feedback

| Anti-pattern | Command | Conf. |
|---|---|---|
| Deploy not gated on tests | read `needs:` of every deploy job — no test job in its transitive `needs` | ✅ |
| Reports lost on failure | test report upload steps without `if: always()` / `when: always` | ✅ |

```bash
# Silenced failures ✅ (check the job is a test/gate)
grep -nE 'continue-on-error:\s*true|allow_failure:\s*true|continueOnError:\s*true|\|\|\s*true\b|-DskipTests|--passWithNoTests|--no-verify' $CI
# Retries on tests ⚠️
grep -nE 'retry:|retryCountOnTaskFailure|nick-fields/retry|--reruns|rerunFailingTestsCount|retries:' $CI pytest.ini pyproject.toml jest.config.* playwright.config.* 2>/dev/null
# Growing skip lists ⚠️: compare over history
grep -rnE '@(Ignore|Disabled)\b|\.skip\(|\bxit\(|pytest\.mark\.skip|t\.Skip\(' --include='*.java' --include='*.kt' --include='*.ts' --include='*.js' --include='*.py' --include='*.go' . | wc -l
# Sleeps in tests ⚠️
grep -rnE '\bsleep\s+[0-9]+|Thread\.sleep|time\.sleep\(' tests/ test/ e2e/ 2>/dev/null
```

## release

| Anti-pattern | Command | Conf. |
|---|---|---|
| Deploy with no post-check | last step of each deploy job is `kubectl apply`/`helm upgrade`/`terraform apply`/`az .* deploy`/`aws .* deploy` with no `rollout status`, `--wait`, `--atomic`, health `curl`, or smoke job after it | ✅ |

```bash
# Helm without atomic/wait ✅
grep -nE 'helm upgrade' $CI | grep -vE -- '--atomic|--wait'
# No rollback job ✅: absence is the finding
grep -nEi 'rollback|rollout undo|helm rollback|swap' $CI
# Different deploy per env ✅: also diff the deploy jobs
ls scripts/ ci/ deploy/ 2>/dev/null | grep -Ei 'deploy[-_](prod|production|staging)'
# Big-bang strategy ✅
grep -rnE 'maxUnavailable:\s*(100%|[0-9]{2,}%)|type:\s*Recreate' k8s/ helm/ charts/ deploy/ 2>/dev/null
# Canary without analysis ✅: then look for `analysis:` / metric checks
grep -rnE 'kind:\s*Rollout|canary' k8s/ helm/ charts/ deploy/ $CI 2>/dev/null
# Skip-tests hotfix ✅
grep -nEi 'skip[_-]?tests|\[skip ci\]|hotfix' $CI
# Migrations ✅ structure
ls -d migrations db/migrate alembic flyway liquibase prisma/migrations 2>/dev/null
grep -nE 'migrate|flyway|liquibase|alembic upgrade' $CI
# Destructive DDL in a release ⚠️
git diff <base> -- '*.sql' ':(glob)**/migrations/**' | grep -iE '^\+.*(drop (table|column)|rename (column|to)|alter column .* type)'
# Manual gates everywhere ⚠️: count per environment
grep -nE 'when:\s*manual|ManualValidation@|type:\s*approval|\binput\s*\(' $CI
# Deploy markers ✅: absence is the finding
grep -nEi 'annotation|deployment marker|datadog.*event|grafana.*annotat|newrelic.*deployment|sentry-cli releases' $CI
```

## security

The secret greps below print the matching line, value and all. Read it to classify the finding,
then record only the kind and `file:line`; never paste the matched text into an output. Where only
presence matters, `grep -l` (files) or `grep -c` (counts) never print the value.

| Anti-pattern | Command | Conf. |
|---|---|---|
| Write-all / missing permissions | `grep -nE 'permissions:\s*write-all' .github/workflows/*`; files without any `permissions:` → `grep -L 'permissions:' .github/workflows/*` | ✅ (🔬 repo default) |
| Self-hosted on public PRs | `grep -nE 'runs-on:.*self-hosted' .github/workflows/*` in workflows triggered by `pull_request` from forks | ⚠️ (🔬 repo visibility/settings) |

```bash
# Secret literals ✅: gitleaks, or grep without it
gitleaks detect --no-git --redact -s .
grep -nE 'AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|glpat-[A-Za-z0-9_-]{20}|xox[bap]-|-----BEGIN (RSA|OPENSSH|EC) PRIVATE KEY' -r .
# Secrets echoed ✅
grep -nE 'echo\s+.*\$\{\{\s*secrets\.|echo\s+\$[A-Z_]*(TOKEN|SECRET|PASSWORD|KEY)' $CI
# `pull_request_target` + PR checkout ✅
grep -lE 'pull_request_target|workflow_run' .github/workflows/* | xargs grep -nE 'ref:\s*\$\{\{\s*github\.event\.(pull_request\.head|workflow_run\.head)'
# Script injection ✅: multi-line `run: |` blocks need `zizmor`
grep -nE 'run:.*\$\{\{\s*github\.(event\.(issue|pull_request|comment|review|head_commit|commits)|head_ref)' .github/workflows/*
# Static cloud keys ✅
grep -nE 'AWS_SECRET_ACCESS_KEY|AZURE_CLIENT_SECRET|GOOGLE_CREDENTIALS|GCP_SA_KEY|ARM_CLIENT_SECRET' $CI
# OIDC in use ✅ (presence = 🟢)
grep -nE 'id-token:\s*write|id_tokens:|role-to-assume|workload_identity_provider|client-id:' $CI
# Unpinned actions ✅
grep -nE 'uses:\s*[^./][^@]+@' .github/workflows/* | grep -vE '@[0-9a-f]{40}\b'
# Unpinned images ✅
grep -nE '^\s*(image|container):\s*\S+' $CI | grep -vE '@sha256:' | grep -E ':latest|:[a-z]+$|image:\s*[^:]+$'
# Remote includes without ref ✅: then check `ref:`
grep -nA2 -E 'include:' .gitlab-ci.yml | grep -E 'remote:|project:'
# Scanning present ✅ (absence = 🔴)
grep -nEi 'codeql|semgrep|sonar|snyk|trivy|grype|dependency-check|dependabot|renovate|gitleaks|trufflehog|checkov|tfsec|zizmor' $CI .github/dependabot.yml renovate.json 2>/dev/null
# Signing / provenance ✅
grep -nEi 'cosign|sigstore|attest-build-provenance|slsa|syft|sbom' $CI
```

## environments

| Anti-pattern | Command | Conf. |
|---|---|---|
| Runtime parity | compare `FROM`, `node-version`, `python-version`, `java-version`, `image:` across environment jobs and Dockerfiles | ⚠️ |
| Env IaC presence | `ls -d infra terraform envs live environments 2>/dev/null` and look for each environment named in the pipeline | ✅ |

```bash
# Config-path fast lanes ⚠️: then check what those paths skip
grep -nE 'paths(-ignore)?:|changes:' -A4 $CI | grep -Ei '(^|[:-])[0-9]+[:-].*(config|\.ya?ml|values|flags)'
# Prod data restores ✅ then read for masking
grep -rnEi 'pg_restore|pg_dump|mysqldump|mongorestore|restore.*(prod|production)|snapshot.*prod' $CI scripts/ 2>/dev/null
```

## infrastructure

| Anti-pattern | Command | Conf. |
|---|---|---|
| `-auto-approve` | `grep -nE 'apply.*-auto-approve' $CI` | ⚠️ (fine when applying a saved plan) |
| Drift schedule | workflows with `schedule:` that run `plan -detailed-exitcode` | ✅ |
| One identity for all envs | the same `role-to-assume`/service connection/secret name used by plan and apply and by every environment | ✅ |

```bash
# Apply without saved plan ⚠️ (read the command)
grep -nE 'terraform\s+apply' $CI | grep -vE 'apply\s+(-input=false\s+)?\S+\.(tfplan|plan|out)\b|apply\s+.*\$\{?\w*[Pp][Ll][Aa][Nn]'
# Plan on PR ✅: in PR-triggered workflows
grep -lE 'terraform plan|tofu plan|atlantis|tfcmt|terraform-plan' $CI
# Concurrency ✅: absence near apply jobs is the finding
grep -nE '^concurrency:|^\s+concurrency:|resource_group:|lockBehavior:' $CI
# Destroy guard ✅
grep -nE 'show -json.*\|.*jq.*(delete|destroy)|resource_changes.*delete|conftest|opa eval' $CI
```
