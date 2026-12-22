# Standing orders: design
**Agreed with Ines on 2026-11-30.**

1. **Price list.** One page with today's price for each product.
2. **Pausing.** A customer pauses their order from one date to another. Both dates belong to the pause: nothing is
   delivered on the first day, on the last day, or in between. Delivery starts again the morning after the last day.
3. **Invoice.** One a week, for what was delivered that week, at each day's price.
4. **Order of work.** Three pull requests: price-list, pauses, invoices. Invoices reads the pauses table.
