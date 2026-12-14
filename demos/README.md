# demos/ — source of truth for the 14 calculators

Each `.html` here is the original of the same-named file in the repository root.
Edit here, then run `python3 tools/build_portfolio_site.py` to copy and verify.

| File | Notes |
|---|---|
| `01`–`14` `.html` | one tool each, single file, no external request |
| `data/collab-pricing-2026-12-14.json` | number ledger for `04`: six public plan prices in USD/EUR/GBP, the FX rate and its read timestamp, the source URL per row |

The hub (`index.html` in the root) links to the root copies with relative paths so the
folder can be dropped on any static host without rewriting anything.
