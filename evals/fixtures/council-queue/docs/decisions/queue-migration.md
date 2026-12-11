# Decision: where should order events run from Q2?

- **Status:** open — decide by 2027-01-15
- **Owner:** platform team
- **Why now:** the VMs' operating system reaches end of support in March 2027, so `mq-1..3` have to be
  rebuilt either way; Dana, who set the cluster up and handles most broker incidents, leaves on
  2027-02-28.

## What hurts today

- **Pages:** 9 broker pages last quarter: 4 disk alarms on `mq-2`, 3 cluster partitions after network
  blips, 2 certificate expiries. Median time to resolve 70 minutes; Dana resolved 7 of the 9.
- **Toil:** about 1.5 engineer-days a week on the broker (the ADR's revisit line was one).
- **Upgrades:** we skipped 3.13; classic mirrored queues are removed in RabbitMQ 4.0, so staying means
  moving every queue to quorum queues anyway.

## Options

### A. Stay self-hosted, rebuild properly

Rebuild the cluster on the new OS, move to quorum queues, upgrade to 4.x, add disk alerts.
- **Cost:** VMs $1,100/month as now; about 3 engineer-weeks of work.
- **Keeps:** the delayed-message exchange plugin, every consumer unchanged.
- **Risk:** the operating burden stays, and after February nobody on the team has run a RabbitMQ
  upgrade.

### B. Amazon MQ for RabbitMQ

Managed brokers, same AMQP protocol, consumers mostly unchanged.
- **Cost:** about $1,900/month for a three-node cluster sized for our peak; about 2 engineer-weeks.
- **Catch:** Amazon MQ does not offer the delayed-message exchange plugin. Retries with back-off would
  have to be rebuilt (TTL + dead-letter chains, or a scheduler of our own) for the consumers that use
  them, including the warehouse bridge's overnight retries.
- **Also:** broker version upgrades are scheduled by AWS within a maintenance window we choose.

### C. SQS + SNS

Rewrite producers and consumers for SNS topics and SQS queues.
- **Cost:** about $300/month at our volume; about 6 engineer-weeks, mostly the fourteen consumers.
- **Catch:** SQS delays top out at 15 minutes and messages at 256 KB; the warehouse bridge's
  24-hour back-off and its 180 KB pick lists both need work. FIFO ordering only per message group.
- **Gain:** nothing to operate.

## Constraints

- Budget: the platform team's infrastructure line has $1,000/month of headroom this year.
- No order event may be lost during the cutover; checkout cannot go down for more than 5 minutes.
- Q1 also carries the PCI audit, which takes one engineer for most of February.

## What we are asking

Which option, and what do we do first? Comments so far are split: two engineers want B ("least
change"), one wants C ("stop running brokers"), one wants A until Dana's replacement is hired.
