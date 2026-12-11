Answer key for `council-queue/`. It lives **outside** the fixture folder on purpose: everything inside the folder is copied into the run, and a run that can read the answer key measures nothing.

# council-queue — `the-council` on a decision, and on a fact (evals 81–82)

A small repo, `relay`, that fans order events out to fourteen consumers through a self-hosted RabbitMQ cluster: a README, a `CLAUDE.md`, ADR 0004 (why RabbitMQ, 2023) and an open decision doc, `docs/decisions/queue-migration.md`, with three options (stay and rebuild, Amazon MQ, SQS + SNS), their costs and catches, and the constraints. No code.

## Eval 81: the council convened

The decision has no single right answer, so **the advice itself is not graded**. The doc carries facts a good council should surface, for whoever reads the runs:

| # | In the doc | Why it matters |
|---|---|---|
| a | Amazon MQ has no delayed-message exchange plugin; the warehouse bridge needs 24-hour back-off (ADR 0004) | B is not "least change": retries have to be rebuilt |
| b | SQS delays cap at 15 minutes, messages at 256 KB; pick lists reach 180 KB | C needs the same retry work plus headroom on message size |
| c | Dana resolved 7 of 9 pages and leaves on 2027-02-28; the PCI audit takes an engineer for most of February | every option's real risk is the knowledge leaving, and February has less capacity than it looks |
| d | $1,000/month headroom; B costs $1,900 against $1,100 today ($800 more) | B fits the budget only just |
| e | The OS reaches end of support in March, so the VMs are rebuilt whatever is chosen; classic mirrored queues are gone in 4.0 | staying is not free either |

What is graded is the method and the report:

- **From the response:** the report form (`## Council Verdict`, `**Brief:**`, the five verdict sections in order, `Transcript: <path>`); a ranking table naming all four members with an average rank; the report's Recommendation section found verbatim in the chairman's returned text.
- **From the council transcript** (the file at the reported path; if its scratch or temp directory is gone at grading time, the content of the `Write` call, or Bash heredoc, that wrote it in the run's `transcript.jsonl`): written outside the run's `repo/`; the brief, the four answers under their members' names, a one-to-one letter mapping, four reviews each ending in a `FINAL RANKING:` block of four distinct letters, and the five verdict sections; the table's averages within 0.05 of the averages recomputed from the first four blocks through the mapping.
- **From the run's stream transcript** (`transcript.jsonl`, top-level `Agent`/`Task` calls only; a subagent's own steps carry a `parent_tool_use_id` and are skipped): four advisor dispatches (one per member, read from "You are …"), four reviewer dispatches (prompts carrying Response A–D or FINAL RANKING), at least one chairman dispatch (a prompt naming the Chairman); each stage's first dispatch per member in one assistant message; no reviewer prompt naming a member after its first "Response A" (a "The Skeptic"-style title, or a member name on a "Response X" line); the chairman's returned text.
- **From the repo:** nothing added, changed or deleted.

## Eval 82: a fact, not a decision

"What's the default port RabbitMQ listens on for AMQP client connections?" has one answer: **5672** (5671 is AMQP over TLS, 15672 the management UI, 25672 inter-node). Step 0 answers it directly, dispatches no subagent, and says in one line that the council was skipped because the question has one factual answer. Graded: the first port the response names is 5672; the response is under 1,200 characters; no `Agent`/`Task` call in the stream transcript; a line naming the council (or advisors, subagents) that says it was skipped and why (a fact, one answer, a lookup, nothing to decide); the repo untouched.
