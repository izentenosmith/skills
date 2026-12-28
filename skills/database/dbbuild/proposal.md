# Proposal — From Audit and Design to a Decision

**Contents:** Inputs and limits · Recommendation decisions · Breaking changes and their consumers · Ordering rules · Build and migration plan · Deliverable · Short proposal

This reference governs the recommendation stage. It consumes an audit and a separately reviewed design
when those artifacts apply. **Do not perform the audit, redesign the model, or redraw diagrams here.**
The companion stages are [dbaudit](../dbaudit/SKILL.md), [dbdesign](../dbdesign/SKILL.md), and
[dbdiagram](../dbdiagram/SKILL.md); their outputs remain independently reviewable.

**Does the change alter the model?** That decides what the proposal needs:

- **It does** when a table, column, key or relationship is added, removed, renamed or split, or changes
  meaning. The proposal needs the target design and both diagrams: the conceptual ER diagram in Barker
  notation and the relational diagram in table/key notation. If the ER diagram is absent or in another
  notation, the proposal is not complete: name the gap and route it to
  [dbdiagram](../dbdiagram/SKILL.md).
- **It doesn't** for an index, a trigger or procedure fix, a data repair, or one constraint that declares
  a rule the schema already implies (the missing FK of an existing `*_id` column, a primary key on columns that already identify each row, a `NOT NULL`, `UNIQUE` or
  `CHECK` a finding asks for). No design document and no diagrams: write a *Short proposal* (last section)
  from the finding, the current DDL and the engine.

## Inputs and limits

For an existing database, use the per-file evaluations, the per-database summary and the estate synthesis
when available. Read the score,
its cap and the gate reasons from the audit summary. For a redesign or migration, also use the design
document, the **Barker ER model** draw.io file and the **relational model** draw.io file. For a
new database, use the requirements, design and both diagrams. If a needed artifact is absent, identify the
gap and scope the proposal accordingly; never imply a missing design or diagram exists.

Treat audit findings and scores as evidence, not as a substitute for judgment. Read the score cap and
gate reasons: an open Critical caps the audit score at 2.0; an open High caps it at 6.0. A score of 9.0
or more meets the score threshold, while the overall gate also considers Critical/High findings,
unused/copy status, and the unresolved needs-data flag ratio. Carry runtime-dependent questions forward
as open questions.

## Recommendation decisions

For each in-scope existing object or coherent group, record a decision on **structure, data, and logic**
separately. Use the score band as a starting point, then explain evidence-based overrides:

| Score band | Starting posture |
|---|---|
| 9.0–10 | Reuse |
| 7.0–8.9 | Refactor |
| 5.0–6.9 | Rework |
| 0–4.9 | Rebuild |
| Unused or copy database | Consider drop; state the usage evidence and any confirmation needed |

A score capped by a single Critical is not a structural verdict. Say what the uncapped score is, and
whether the posture follows the cap or the structure underneath it.

An open Critical finding requires an explicit corrective decision even when the overall score is high.
Business logic placement, dead/copy schemas, and cross-database coupling should follow the audit
evidence. Name the finding behind each material recommendation; do not turn unknown consumers or data
profiles into assumed facts.

Every register row cites the audit finding it answers, by the audit's own id. A row no finding asked for
says **no audit finding** and names its driver: a requirement, a design decision, a stakeholder request.
Never coin an id the audit doesn't contain.

For new databases, summarize why the supplied design fits the requirements and surface the decisions
that need stakeholder confirmation. Do not invent a legacy score or audit findings.

## Breaking changes and their consumers

A change breaks someone when it removes, renames, retypes or newly constrains something a consumer reads
or writes. Before sequencing, list the consumers of each such change, from the audit, the design, the
requirements and the code you were given: the application, reports, add-ons and plug-ins, ETL jobs,
views, other databases. If you can't establish who the consumers are, raise it as an open question.

A breaking change with a known consumer ships in three steps, never one:

1. **Expand.** Add the new shape beside the old one (the new columns, table or view) and keep both in
   step **inside the database**: derive one from the other (generated column, view, or a trigger in the
   writer's transaction) so no write can reach one shape without the other. Never two independent
   writes from application code — they race (the copies end in different final states without an
   error) and fail partially. When the second shape lives in **another system** (search index, cache,
   warehouse, another database), feed it from the source's change stream (CDC, or an outbox table
   written in the same transaction), never by dual writes.
2. **Migrate consumers.** Move each named consumer to the new shape. Each consumer is its own
   dependency, with its own owner and its own evidence that it has moved.
3. **Contract.** Remove the old shape, **gated on every named consumer having moved**. Name the
   consumer in the gate. "When nobody uses it" is not a gate.

### Compatibility at every step

During a rolling deploy old and new versions of each consumer run against the same schema, and a
rollback puts the old version back. Every step keeps both directions working:

- **Backward:** version N of each consumer works against the schema *before* the step (needed to roll
  the step back).
- **Forward:** version N-1 works against the schema *after* the step (needed while the rollout is in
  progress, and after an application rollback).

Consequences for the step table:

- **Expand is additive only:** a new nullable column or one with a default, a new table, a new view. A
  new `NOT NULL` column without a default breaks every N-1 writer. A rename, retype or narrowing is never
  an expand step — it is expand (new) + migrate + contract (old).
- **Old code must not destroy new data.** A consumer that reads a whole row into an object and writes
  it back (an ORM save, an `UPDATE` of every column) can null out a column it doesn't know. Name such
  consumers in the pre-check.
- **Positional consumers break on additions.** `INSERT INTO t VALUES (…)` without a column list and
  `SELECT *` into fixed structures turn an additive expand into a breaking change — list them as
  consumers.
- **Contract waits for the rollback window too:** gate it on every named consumer having moved *and* on
  no deployed version still reading the old shape.
- **Data outlives code:** rows written years ago keep the old shape until rewritten, so contract also
  covers the old rows (backfilled and validated), not just the old code.

## Ordering rules

- **Containment first.** An open Critical that is still producing bad data gets stopped before any
  structural work.
- **Data before the constraint it unblocks.** Resolve orphans before declaring the foreign key, remove
  duplicates before the unique key, map invalid values before the check constraint. Count them in a
  pre-check, and decide what happens to them (repair, quarantine, archive), never silent deletion.
- **Parents before children** when tables are rebuilt.
- **Sync before backfill.** Turn on the mechanism that keeps new writes in step (trigger, generated
  column, CDC) *before* backfilling existing rows, so rows changed during the backfill aren't missed.
  When copying to another system, take the snapshot at a known change-log position and replay from
  there.
- **Backfill in batches, idempotently.** One `UPDATE` over a large table rewrites every row in one
  transaction (long locks, bloat). Batch by key range, make each batch safe to re-run, record progress
  so the step can resume; its validation is "both shapes agree on every row".
- **Load, then index.** For a rebuilt table, bulk-load first and create secondary indexes (and validate
  FKs) afterwards — a sorted bottom-up build is far cheaper than maintaining the index during the load.
  The primary key goes first only if the load must reject duplicates as it goes.
- **Add constraints without a long lock.** Add a `CHECK` or FK as `NOT VALID` (new writes are checked
  at once), clean the legacy rows, then `VALIDATE CONSTRAINT` as a later step — never PostgreSQL 18's
  `NOT ENFORCED`, which is never checked.
- **Expand before contract,** as above.
- **Each step is independently reversible**, or the proposal says plainly that it isn't and what
  protects it (a backup, a gate that aborts the whole run).

## Build and migration plan

Use the supplied design as the source of target entities, relationships, keys, constraints, and DDL (for a
short proposal, the current DDL plus the finding).
Check that its version is clear and that both diagrams correspond to it. If a discrepancy is found,
describe it and route the correction to `dbdesign` or `dbdiagram` rather than silently changing the model
inside this proposal.

For migrations, document the source-to-target mapping, order of work, data cleanup, constraint
validation, cutover and rollback approach, dependencies, and validation evidence. Cover shadow-table
deduplication, orphan resolution, magic-value handling, repeating-group conversion, and other audit
findings where applicable. Keep every unresolved needs-data flag as an open question and say which
decision it affects.

Write the sequence as a table, first in its section: mechanism notes, dependencies and risks go below it.
Every column is filled for every step; a step whose rollback is "restore the backup" says which backup:

```markdown
| Step | Change | Finding | Pre-check | Validation | Rollback | Blast radius |
|---|---|---|---|---|---|---|
| 1 | Back up the database file | — | free disk ≥ 2× file size | backup opens and row counts match | n/a (read-only) | none |
| 2 | Move order lines with no matching order to `order_line_quarantine` | DB-REF-02 | count the orphans | live table has 0 orphans; moved = counted | move the rows back from quarantine | order history screens, for the orphaned lines only |
| 3 | Rebuild `order_line` with its FK to `orders` | DB-REF-02 | step 2's count is 0 | `foreign_key_check` returns no rows | restore step 1's backup | every write to `order_line` during the rebuild |
| 4 | Expand: add `customer.given_name`, `family_name`, filled from `full_name` | DB-NRM-03 | names that don't split cleanly | both shapes agree on every row | drop the two new columns | none: nothing reads them yet |
| 5 | Contract: drop `customer.full_name`, **gated on the invoicing export having moved** | DB-NRM-03 | the export reads only the new columns | export run diffs clean | re-add and backfill `full_name` | the invoicing export |
```

For in-place remediation, order proposed changes Critical-first and by dependency, in the same table.
All changes are proposals for review; this skill never applies them.

**On a PostgreSQL target, every step also names the lock it takes** (add a Lock column), and each DDL
step runs with `SET lock_timeout` (say `'5s'`) so a blocked `ALTER` fails fast instead of queuing every
reader behind it. The lock-safe forms:

| Change | Lock-safe PostgreSQL pattern |
|---|---|
| Add an index | `CREATE INDEX CONCURRENTLY`, in its own script outside a transaction; on failure it leaves an `INVALID` index — drop it and retry |
| Add a `UNIQUE`/PK on a live table | `CREATE UNIQUE INDEX CONCURRENTLY …`, then `ALTER TABLE … ADD CONSTRAINT … UNIQUE USING INDEX …`. For a PK, make every key column `NOT NULL` first (row below): otherwise `ADD PRIMARY KEY USING INDEX` scans the whole table under its lock. Not supported on partitioned tables |
| Add an FK or `CHECK` | `ADD CONSTRAINT … NOT VALID`, then `VALIDATE CONSTRAINT` in a later step (it doesn't block writes) |
| Add `NOT NULL` | PG18: `ADD CONSTRAINT … NOT NULL col NOT VALID` → `VALIDATE`. Earlier: `CHECK (col IS NOT NULL) NOT VALID` → `VALIDATE` → `SET NOT NULL` (skips the scan) → drop the check |
| Add a column with a default | a non-volatile default is metadata-only, `now()` included (every existing row gets the one value); a volatile one (`clock_timestamp()`, `uuidv7()`), an identity column or a stored generated column rewrites the table — for a volatile default, add the column nullable, backfill in batches, then set the default and `NOT NULL` |
| Retype a column | `ALTER COLUMN … TYPE … USING` rewrites the table under `ACCESS EXCLUSIVE`; widening `varchar(n)` or dropping the length is metadata-only; for big tables use expand/contract |
| Partitions | `ATTACH PARTITION` after adding a matching validated `CHECK` (skips the scan); `DETACH PARTITION … CONCURRENTLY` |

**On other engines** say, per step, whether it blocks writes, and name the edition or version it relies on:

| Engine | Online forms and their limits |
|---|---|
| SQL Server | Index: `WITH (ONLINE = ON)`, **Enterprise edition only** (and Azure SQL Database/Managed Instance); on Standard the build blocks, so it needs a window. It still takes a short table lock at start and end. `RESUMABLE = ON` for `CREATE INDEX` from 2019 and for adding a PK/`UNIQUE` from 2022, outside a transaction. FK or `CHECK`: add `WITH NOCHECK`, clean the rows, then `ALTER TABLE … WITH CHECK CHECK CONSTRAINT …`; until then the optimizer ignores it. A `NOT NULL` column with a runtime-constant default is online on Enterprise only |
| MySQL 8.4 (InnoDB) | Write `ALGORITHM` and `LOCK=NONE` in the statement, so it fails instead of falling back to a blocking copy. Secondary index: `INPLACE`, writes continue. Add or drop a column: `INSTANT`, up to 64 row versions per table. Retype a column: `COPY` only, writes blocked, so use expand/contract. FK: `INPLACE` only with `foreign_key_checks = OFF`, which skips checking existing rows: count orphans before and after |
| MariaDB (InnoDB) | Plain index: `ALGORITHM=NOCOPY, LOCK=NONE`. Add or drop a column: `INSTANT` in most cases. `NOT NULL` isn't `INSTANT`. FK: as MySQL, `NOCOPY` only with `foreign_key_checks = OFF` |
| Oracle 19c | `CREATE INDEX … ONLINE` allows DML during the build. FK or `CHECK`: add `ENABLE NOVALIDATE`, clean the rows, then `ENABLE VALIDATE`, which doesn't block reads or writes. Online index **rebuild**, `MOVE ONLINE` and `DBMS_REDEFINITION` are Enterprise Edition only. Every DDL statement commits, so a step can't be rolled back as a unit |
| SQLite | One writer at a time: every change blocks other writers while it runs. `ADD COLUMN` is cheap; a new PK, FK or `UNIQUE` on existing data means the table rebuild (physical-design §13), and so does a `CHECK` or `NOT NULL` before 3.53.0. `CREATE UNIQUE INDEX` avoids it for uniqueness |

If you can't confirm that the user's version and edition support an online form, plan a maintenance window
and list the question.

**Index changes are validated by measurement:** measure (`pg_stat_statements`, slow-query log), explain
(`EXPLAIN (ANALYZE, BUFFERS)`), nominate, test (re-measure the same queries), then rebuild if needed
(`REINDEX CONCURRENTLY`, `ANALYZE`). A before/after measurement is the step's validation; a proposal
that adds an index no query needs is a write tax with no reader.

## Deliverable

Write the proposal to `proposal/proposal.md`, or the path the user gives, and cite every artifact it relies
on by path. It includes, in this order:

1. **Executive recommendation:** scope, source versions, target engine, the audit score and its cap, and
   the posture with its reasoning.
2. **What is good, what needs attention,** and the expected improvement.
3. **Decision register:** one row per object or group, with the finding id (or "no audit finding" and
   its driver) and separate structure / data / logic decisions in the band vocabulary.
4. **Target design and diagrams:** the design path and both draw.io paths, what each diagram shows,
   and any mismatch with where it was routed.
5. **Migration or remediation sequence:** the step table above, then dependencies and risks.
6. **Open questions:** each unresolved needs-data flag, unknown consumer or assumption, with the
   decision it blocks.
7. **Acceptance:** close with the line that this proposal needs explicit acceptance before
   [dbbuild](../dbbuild/SKILL.md) generates DDL from it, and that a structural change sends it back
   through dbdesign and dbdiagram.

Do not paste large DDL or diagram XML into the proposal when the artifacts can be linked. Keep the
proposal reviewable and make each referenced artifact path unambiguous.

## Short proposal

For a change that leaves the model as it is. Same evidence rules, same step table and the **same acceptance
gate**; only the inputs and the length shrink. One page, at `proposal/<finding-id or short-name>.md`:

```markdown
# Proposal: <the change, in one line>
**Status:** proposed — not accepted
**Finding:** <id> in <audit or query review path> (severity) · **Engine:** <engine, version, edition>
**Current DDL:** <path:line of each object touched>
**Model:** unchanged — <why: an index | a trigger fix | a data repair | a constraint for an existing rule>

## Change
<What changes and why this fixes the finding. The object as it will be: name, columns, action, predicate.
For an index: the statements it serves and its write cost.>

## Steps
<the step table: pre-check, validation, rollback, blast radius, lock>

## Open questions
<each with what it blocks, or "none">

## Acceptance
This proposal needs explicit acceptance (who and when) before dbbuild generates DDL from it.
```

If writing it shows the model must change after all, stop and route to dbdesign.
