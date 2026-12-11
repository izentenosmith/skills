# relay

Order-event fan-out for the shop: the checkout service publishes `order.*` events, and fourteen
consumers (fulfilment, invoicing, loyalty points, email, the warehouse bridge, analytics export, …)
read them from RabbitMQ.

## Running it

- **Broker:** RabbitMQ 3.12, a three-node cluster on our own VMs (`mq-1`, `mq-2`, `mq-3`), classic
  mirrored queues, the `rabbitmq_delayed_message_exchange` plugin for retries with back-off.
- **Producers:** `checkout` (Python, `pika`), `returns` (Python).
- **Consumers:** fourteen Python workers under `consumers/`, each with its own queue, a dead-letter
  queue, and per-message TTL on its retry queue.
- **Volume:** about 2.1 million messages a day, peaks of 900 msg/s during sales; largest message 180 KB
  (the warehouse bridge's pick lists).

## Who runs it

The platform team: four engineers, one on call each week. Paging rules are in `docs/oncall.md`
(not in this repo).

Design records are in `docs/adr/`; open decisions in `docs/decisions/`.
