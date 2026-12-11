# ADR 0004 — RabbitMQ for order events

- **Status:** accepted, 2023-03-14
- **Deciders:** platform team

## Context

Checkout called each downstream system over HTTP and a slow consumer stalled checkout. We needed a
broker between them. Candidates were RabbitMQ, Kafka and SQS/SNS.

## Decision

RabbitMQ, self-hosted on three VMs.

- Per-consumer queues with dead-lettering fit fourteen independent consumers with different retry
  needs better than one Kafka topic with consumer offsets.
- The delayed-message exchange plugin gives us retries with back-off of up to 24 hours, which the
  warehouse bridge needs (the warehouse API is down every night from 01:00 to 05:00).
- At the time the team had a RabbitMQ expert (Dana) and no AWS account for production.

## Consequences

- We operate the broker ourselves: upgrades, disk, certificates, cluster partitions.
- Retries depend on a community plugin.
- Revisit if operating the cluster costs more than one engineer-day a week.
