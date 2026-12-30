# Detection Signals — What to Look For in Design Artefacts

> Phrases, structures and greps that point at each anti-pattern in [`review-rubric.md`](review-rubric.md),
> with a **confidence tag** (✅ decidable / ⚠️ proxy / 🔬 needs-data — see [`scoring.md`](scoring.md)).
> Design evidence is prose and pictures as much as code: architecture docs, ADRs, diagrams
> (Mermaid, PlantUML, draw.io XML), sequence diagrams, OpenAPI/AsyncAPI specs, IaC, runbooks, an
> existing threat model.
>
> A match is a **candidate**. Read it in context: "the internal network is trusted" under
> *Rejected alternatives* is the opposite of a finding. And **silence is a proxy**: a doc that never
> mentions revocation is ⚠️ until the code or the owners confirm.
>
> Greps assume a repo with docs under `docs/`, `adr/`, `architecture/` or similar; adjust the paths.
> In the blocks, each comment names the anti-pattern, its tag and how to read the result. `cut -d: -f1,2`
> keeps file and line only, because source and config lines can hold secrets: open the line itself.

## Inventory

```bash
# Design documents
find . -type f -not -path './node_modules/*' | grep -iE '(adr|architecture|design|threat|security|rfc).*\.(md|adoc|rst|txt)$'
# Diagrams
find . \( -name '*.drawio' -o -name '*.puml' -o -name '*.mmd' -o -name '*.dsl' \) -print -o -name '*.md' -exec grep -l '```mermaid' {} +
# Existing threat-model files
find . \( -name '*.tm7' -o -name '*threat*.json' -o -name 'tm.py' -o -name 'threagile*.yaml' \)
# API specs
find . \( -name 'openapi*.y*ml' -o -name 'swagger*.json' -o -name 'asyncapi*.y*ml' -o -name '*.proto' \)
# Entry points in code (to reconstruct the DFD): route decorators and registrations
grep -rnE '@(Get|Post|Put|Delete|Patch|Request)Mapping|app\.(get|post|put|delete|patch)\(|router\.|@app\.route|path\(|\[Http(Get|Post)' --include='*.java' --include='*.kt' --include='*.ts' --include='*.js' --include='*.py' --include='*.cs' --include='*.go' .
# Outbound integrations
grep -rnoiE 'https?://[a-z0-9.-]+' --include='*.yaml' --include='*.yml' --include='*.json' --include='*.env.example' --include='*.properties' --include='*.tf' . | sort -u
# Diagram and model dates vs architecture change
git log -1 --format=%cs -- <threat-model-file>; git log -1 --format=%cs -- <iac-or-arch-dir>
```

Trust zones in IaC: VPCs/VNets, subnets, security groups, network policies and IAM roles are the
boundaries the platform actually enforces.

## scope

```bash
# Goals without subjects ✅
grep -rniE '\b(shall|must|should) be (secure|protected|safe)\b' docs/
# Software-only system definition ⚠️ — returns nothing, and the DFD's external entities have no admin, operator, support, help desk, customer or partner
grep -rniE 'help ?desk|support (agent|tool)|password reset|account recovery|onboarding' docs/
# No asset register ✅ — no section titled assets, data inventory or data classification
# Hazard kept ⚠️ — also data stores holding secrets, biometrics or plaintext PII
grep -rniE 'store (all|every)|keep (forever|indefinitely)|retain(ed)? for ever|central (vault|store) of' docs/
# Sprawling TCB ⚠️ — most components inside one boundary; "trusted" applied to CI, IdP, admin tooling without analysis
grep -rniE '\btrusted (service|component|zone|network)\b' docs/
# Control with missing axis ⚠️ — lines with no mechanism or owner nearby; controls table without owner/test columns
grep -rniE 'mitigat(ed|ion)' docs/
# Model built from the docs alone ✅ — returns nothing; the model cites no code path, IaC file or config; tree nodes marked mitigated with no component or control ID
grep -rniE 'misuse|abuse case|must not be (able|possible)' docs/
```

## adversaries

```bash
# No adversary model ✅ — no section on adversary, attacker, threat actor or opponent; or only these
grep -rniE '\b(hackers?|malicious users?)\b' docs/
# Scaling attacks ignored ⚠️ (✅ when stated absent) — returns nothing while the spec has auth, signup, reset or payment endpoints
grep -rniE 'rate.?limit|throttl|captcha|bot (detection|protection)|breached|pwned|anomal' docs/ src/ | cut -d: -f1,2
# Insiders omitted ✅ — matches here, and no insider in the adversary list
grep -rniE '\b(admin|support|operator)s? can (see|view|access|edit|change|reset)\b' docs/
# No abuse analysis ⚠️ — features shared account, family, delegate, location sharing or view as, with no abuse section
# Security by user vigilance ✅ — offered as a mitigation
grep -rniE 'users? (should|must|will) (verify|check|notice|confirm)|educat(e|ion) users|awareness training' docs/
# Recovery by assertion ✅
grep -rniE '(support|agent|help ?desk).{0,40}(reset|unlock|change).{0,40}(password|mfa|2fa|email)' docs/ runbooks/
```

## boundaries

```bash
# "Internal means trusted" ✅
grep -rniE 'internal (network|traffic|services?) (is|are) trusted|behind the (firewall|vpn|load balancer)|trusted network|no auth(entication)? (needed|required) (internally|inside)' docs/
# Crossing with no decision (spec) ✅ — also no `security` at the root and none per operation
grep -nE '^\s*(- )?security:\s*\[\s*\]' openapi*.y*ml
# Crossing with no decision (code) ✅ after reading — handler files with no authorisation call; read each state-changing route
grep -rLE 'authorize|PreAuthorize|permission|policy|can\(|has_perm|requires_auth' <handlers-dir>
# Authorisation only at the edge ✅ — also batch jobs, admin scripts, direct DB access or presigned URLs that skip the service
grep -rniE '(gateway|api gateway|ingress|frontend|ui) (handles|does|enforces) (auth|authori[sz]ation)' docs/
# Unauthenticated service-to-service ⚠️ — returns nothing: no mTLS, service tokens or network policies in IaC/manifests
grep -rniE 'mtls|peerauthentication|serviceaccount token|networkpolicy|spiffe' . | cut -d: -f1,2
# Missing or stale DFD ✅ — no diagram; older than IaC/arch changes (inventory dates); components in IaC absent from it
# Shared intermediate / cascade ✅ — also one IdP, CI system, log pipeline, admin group or signing key used by systems of different trust
grep -rniE 'shared (service )?account|shared (key|secret|credential)|same (key|credential) (for|across)' docs/
# Write-up from low trust ✅ — flows from monitoring, analytics, CI or partner components into prod stores or control systems; CI with prod write credentials
# Confused deputy ⚠️ — also features fetch URL, import from link, webhook, proxy; downstream calls with a service identity instead of the user's
grep -rniE 'on behalf of|impersonat|service account (calls|accesses)' docs/
# Over-privileged component ✅ — IaC roles with `*`, Owner, roles/owner or cluster-admin bound to app identities
# Component straddling trust domains ⚠️ — flags choosing which checks run; internal and public routes on one listener
grep -rniE 'if .*(is_?admin|internal|trusted|skip_?(auth|check))' <src> | cut -d: -f1,2
```

## policy

```bash
# No stated model ✅ — no section authorisation model, access control, roles or permissions; per-user grants in seed data or IaC
# Tenancy implicit ⚠️ — multi-tenant product, and the matches never say how tenant is checked per request
grep -rniE 'tenant' docs/
# Integrity without invariants ✅ — also ledger/balance tables written by several services
grep -rniE 'update (balance|ledger|wallet)|manual (adjustment|correction)' docs/ runbooks/
# Single principal for grave actions ✅ — also runbooks with one actor for run in prod, delete, drop, export key, change payee
grep -rniE '(single|one) approv(al|er)|self.?approv|auto.?approv' docs/
# Checker can change what they check ✅ — approval workflow allowing edits after approval; same role creates and approves
# Silent break-glass ✅ — with no alert, review or log nearby
grep -rniE 'break.?glass|emergency access|override|god mode|superuser|impersonate user' docs/
# Temporary as permanent ⚠️ — on a control
grep -rniE '\btemporar(y|ily)\b|for now|TODO.{0,20}(auth|security)|will (add|fix) (later|in v2)' docs/ src/ | cut -d: -f1,2
# Roles spanning contexts ✅ — role-to-field matrix; support can view full record; one staff role
# Inference ignored ⚠️ — claims with no linkage analysis; analytics APIs with exact small counts
grep -rniE 'anonymi[sz]ed|de.?identified|pseudonym|hash(ed)? (email|phone|ssn|id)' docs/
# Circumventable rule or self-grantable role ⚠️ — read each for a rule against targeting yourself; limits enforced on one path to an outcome
grep -rniE 'delegat|impersonat|act[ _-]as|assign[_ ]role|grant[_ ]permission|invite' docs/ <src> | cut -d: -f1,2
```

## protocols

```bash
# Static authenticator ✅ — also specs with only `apiKey` security schemes for high-value operations
grep -rniE 'api.?key (is|as) (the )?(only )?auth|device (id|serial) (to|for) authenticat|account number (to|for) (verify|authenticat)' docs/
# Replayable requests ⚠️ — state-changing operations with no nonce, timestamp, Idempotency-Key or signature headers in the spec
# SMS or session-only approval ✅ — for payment, payee change or admin actions; approval text without payee/amount
grep -rniE '\bsms\b.{0,40}(otp|code|2fa|mfa|verif)|one.?time (password|code)' docs/
# No key lifecycle ⚠️ — returns nothing while keys are listed
grep -rniE 'rotat|revok|key (destruction|ceremony)|compromis' docs/
# Fleet-wide or derived key ✅
grep -rniE '(same|single|one|master|global) key (for|across|on) (all|every)|derive[sd]? .{0,20}from (serial|device id|email|user ?id)' docs/
# Irrevocable tokens ✅ — also JWT `exp` far in the future; no revocation list or introspection
grep -rniE 'expires?_?in.{0,10}(30d|90d|365d|never)|non.?expiring|long.?lived (token|key)|refresh token' docs/ src/ config/ | cut -d: -f1,2
# `alg: none` / weak JWT ✅ — also a shared HMAC secret across services
grep -rniE "[\"']?alg[\"']?\s*[:=]\s*[\"']?none|algorithms?\s*[:=]\s*\[?\s*[\"']?(none|HS256)" src/ config/ | cut -d: -f1,2
# Token as identity ⚠️ — without OIDC ID-token validation
grep -rniE 'access token (proves|identifies|as identity)|login with oauth' docs/
# Crypto without mode / misuse ✅ — AES lines that name no authenticated mode, then broken primitives; also custom cipher code
grep -rniE '\bAES([^a-z]|$)' docs/ src/ | grep -viE ':[0-9]+:.*(GCM|CCM|SIV|Poly)' | cut -d: -f1,2
grep -rniE '\bECB\b|\bDES\b|3DES|\bMD5\b|\bSHA-?1\b|\bRC4\b' docs/ src/ | cut -d: -f1,2
# Opaque randomness ✅ — near token/key generation
grep -rnE 'Math\.random|new Random\(|random\.random\(|rand\(\)|mt_rand' src/ | cut -d: -f1,2
# Legacy TLS for compatibility ✅
grep -rniE 'tls ?1\.[01]|sslv3|for (backward|legacy) compatibility' docs/ config/ | cut -d: -f1,2
```

## resilience

```bash
# Single mechanism per hazard ✅ — no hazard × mechanism matrix; one mitigation for an outcome marked critical
# Fail-open ✅ — also circuit-breaker fallbacks that return permit
grep -rniE 'fail.?open|allow on (error|timeout)|(unavailable|timed? ?out|times out|is down|fails|on error).{0,80}(allow|skip|bypass|proceed|continue|without)' docs/ src/ | cut -d: -f1,2
# Weaker fallback ⚠️ — without the same checks
grep -rniE 'offline mode|degraded mode|legacy (path|endpoint|mode)|fallback to' docs/
# Backup equals redundancy ✅ — also no restore test
grep -rniE '(replica|replication|raid|multi.?az|geo.?redundan).{0,40}(backup|recover)' docs/
# Work before auth ⚠️ — public endpoints that render, query, upload, report or export before authentication
# Monitoring without response ✅ — with no owner/time
grep -rniE '(detected|caught|covered) by (monitoring|siem|alerts?|logging)' docs/
# Mutable evidence ⚠️ — with no immutable, append-only, WORM or separate account; audit logs in the store/account the admins control
grep -rniE 'audit (log|trail)' docs/
# Frozen assurance ✅ — used as the assurance argument; model older than arch changes (inventory dates); no disclosure policy
grep -rniE 'iso ?27001|soc ?2|pci' docs/; ls SECURITY.md .well-known/security.txt 2>/dev/null
# No incident plan ✅ — no incident response, runbook, on-call or contact list doc
# Misaligned incentive ⚠️ — risk owner a team that doesn't bear the loss; customer terms shifting fraud loss to users
```

## Needs-data (always 🔬 unless evidence is supplied)

Whether production matches the design; whether dual-control procedures are followed; who holds key
shares in practice; whether alerts reach a person; whether restores have worked; actual token
lifetimes in the identity provider; whether the help desk follows the verification script. Ask for
the evidence; list each as a flag by name.
