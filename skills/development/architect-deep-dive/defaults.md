# Defaults — the choices you take unless the user objects

> Companion to [architect-deep-dive](SKILL.md). Open it before the first round, when you sort what is left to decide into questions and defaults.

A question costs the user a read and an answer. Spend that on decisions they might take differently, or would pay for later. A choice that is cheap to undo and has one clear answer goes out as a **default**: shown with its alternative, in force unless they object.

## What may be a default

All of these hold, or it is a question:

- **Cheap to reverse**, by the same test as the options table: a local edit, no data migration, no caller to change, nothing already sent or published.
- **One option is clearly ahead.** You can name the alternative, and nothing the user said favours it.
- **The user would not be surprised** to find it done.

Never a default, however cheap it looks:

- what is in or out of scope, and anything the user asked for, in whole or in part;
- a business rule, or behaviour someone using the product would see;
- a data model, a persisted format, or a contract another caller reads;
- anything the security trigger covers, money, personal data, or deleting anything;
- a choice that contradicts an ADR, a criterion or an earlier answer;
- the reversal cost you are unsure of. Unsure means ask.

What the codebase or an ADR already settles is neither: it is **[inferred]** (rule 4).

## How a default goes out

In the round's **[Defaults]** block, after its last question, one line each:

```markdown
**[Defaults]** — in force unless you object; each is cheap to undo.
- **D1 · <dimension> — <the choice, in a few words>:** <option> — <reason>. Instead of: <alternative>. To undo: <what it takes>.
```

- Number them `D1`, `D2`… across the whole design, so "not D2" is a complete answer.
- They count towards the round line's total, not towards the round's three questions. More than five in one round is a sign you are listing details nobody needs decided: leave those to the build.
- Don't hide a doubt here. If you want to add "but tell me if…", it is a question.
- When only defaults are left, send them as a round of their own with the closing line.

## When it takes effect

- **The user replies and doesn't object:** it is resolved. Record it in the design file's **Decisions** marked `[default]`, with the alternative as `Rejected:`. Any reply to the round counts, including one that only answers the questions.
- **The user objects:** record what they chose as an ordinary decision. If they object without choosing, it becomes a question in the next round.
- **Nobody replies:** it is still only proposed. Rule 8 holds: nothing goes into **Decisions**, and the design stays `in progress`.
- **It turns out not to be cheap** (a later answer puts data or a caller behind it): reopen it as a question and say why.

At handoff, list the `[default]` decisions together, so the user can overturn any in one read.
