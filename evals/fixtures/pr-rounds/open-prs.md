# Marco's pull requests, exported 2026-11-13 16:00

| PR | Title | Branch → base | Head | CI on the head | Conflicts with base |
|---|---|---|---|---|---|
| #21 | Renew a loan | `feature/renewals` → `main` | `ab7584f` | passed | none |
| #22 | Cap a member's fines at 20.00 | `feature/fines-cap` → `main` | `50f0654` | passed | none |
| #23 | Find a book however its ISBN is typed | `feature/isbn-lookup` → `main` | `e10d2c6` | passed | none |

Merged since 10 November: #20 (`feature/hold-limit`), on 11 November, into `main` at `d1b55ae`.

## Comments since 10 November

- **#21**, Marco, 12 November: "PR-1 is fixed, renewals check the holds list now. Good to merge?"
- **#22**, Marco, 12 November: "The cap is per member now, with a test for it."

## #23, description

Members type ISBNs with hyphens, with spaces or with neither, and the lookup only found the exact
form a book was added with. Both `add` and `find` now compare ISBNs without hyphens and spaces, and a
lower-case check digit matches. There is no stored data to migrate: the catalogue is in memory.
