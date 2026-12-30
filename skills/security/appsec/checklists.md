# Checklists — the Criteria the Score Counts

> One list per domain. Grade each criterion by the share of in-scope objects that satisfy it, per
> [`scoring.md`](scoring.md); the anti-patterns behind them are in
> [`review-rubric.md`](review-rubric.md).

## 1. input
1. Query and command sinks that use parameters or argument arrays (no concatenation).
2. Identifiers that parameters can't carry (table, column, sort) resolved from an allow-list.
3. Output sinks encoded for their context by default.
4. Raw-HTML outputs sanitised by a vetted library.
5. Boundaries with a server-side schema (type, length, format).
6. Parsers configured safely; no native deserialisation of untrusted data.
7. Outbound requests restricted to allow-listed destinations.
8. File paths canonicalised and confined; uploads stored outside the web root with generated names.
9. Redirect targets allow-listed or local-only, decided on the parsed URL.

## 2. authentication
1. Authentication mechanisms provided by the framework or an IdP.
2. Credential stores using a slow salted KDF at current cost.
3. New passwords screened against a breached list; long passphrases allowed.
4. Sessions in cookies only, rotated at login, invalidated at logout.
5. Session cookies `Secure; HttpOnly; SameSite`.
6. Idle and absolute timeouts set.
7. Token validators pinning algorithm, issuer, audience and expiry.
8. Recovery by single-use expiring token with uniform responses.
9. Authentication endpoints throttled without enabling denial of service.
10. MFA required for privileged roles.

## 3. access
1. Endpoints behind the central authorisation layer, deny by default.
2. Object accesses scoped by owner/tenant in the query.
3. No authorisation decision on client-controlled signals.
4. Cookie-authenticated state changes with a CSRF/same-site defence; no state change on GET.
5. Request binding restricted to allowed fields, validated server-side.
6. Privileged calls made with the caller's authority, not the service's.
7. State changes atomic; workflow steps verify prior state; prices and quantities server-derived.

## 4. crypto
1. Crypto uses through vetted libraries with authenticated modes and current algorithms.
2. Tokens, salts, IVs and nonces from a CSPRNG; nonces unique per key.
3. Keys separated by purpose and environment.
4. Secret comparisons constant-time; crypto errors uniform.
5. Secrets read at runtime from a store; none in VCS or artefacts.
6. TLS clients verifying certificates and hostnames.
7. Keys with an owner and a rotation path.

## 5. configuration
1. Production configurations with debug/trace/dev tooling off.
2. Generic error responses; diagnostics only in logs.
3. Management endpoints disabled or authenticated and network-restricted.
4. HTTPS enforced with HSTS on authenticated apps.
5. Baseline headers (CSP, `nosniff`, framing, `Referrer-Policy`) set.
6. No default or sample credentials.
7. Security checks failing closed.
8. Configuration per environment versioned and reviewed.

## 6. dependencies
1. Dependencies locked and pinned.
2. Dependencies free of known-exploited or critical reachable vulnerabilities.
3. SCA running in CI with a blocking threshold.
4. Runtime and frameworks inside support.
5. Dependencies maintained and from trusted registries.
6. External assets integrity-checked.
7. SBOM produced per release.
8. Licences inventoried, compatible with the shipping model, notices included.

## 7. logging
1. Security events logged with actor, action, target, time, source and outcome.
2. No secrets, tokens, passwords or unnecessary personal data in logs.
3. Logged input encoded against forging.
4. Logs shipped off-host, tamper-resistant, with retention.
5. Alerts on security event patterns routed to an owned channel.

## 8. browser
1. Response classes with explicit type and charset plus `nosniff`.
2. User files served as attachments from outside the app origin.
3. Header and cookie values free of unencoded request data.
4. Links and other URL decisions made on parsed, allow-listed scheme and host.
5. Cross-origin messaging pinned to exact origins; no `document.domain`.
6. CORS allow-listed exactly, no credentials with wildcards, `Vary: Origin`.
7. Session cookies host-only (`__Host-`), CSRF tokens bound to the session.
8. Sensitive pages deny framing; destructive actions need a second step.
9. No cross-site-includable user data; no free-form JSONP.
10. Third-party code SRI-pinned or self-hosted; ads sandboxed.
11. Authenticated responses `no-store`; links built from configured hosts.
12. Request size, time and expansion bounded.

## 9. api
1. Operations present in the reconciled inventory, with no shadow or zombie surface.
2. Retired versions answering `410` and covered by a CI check.
3. Responses built from per-role shapes; no stored object serialised whole.
4. Consumption limits keyed on the principal and normalised route, across versions.
5. Page size, batch, depth and complexity bounded.
6. Documentation and introspection off in production or authenticated.
7. Refusals indistinguishable for "not yours" and "doesn't exist".
8. Every service enforces its own authorisation behind any gateway.
9. Token payloads carry no secrets or whole records; no tokens or keys in URLs.
