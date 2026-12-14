# auto-webtool-studio — 14 single-file Korean web calculators + a portfolio hub

Fourteen one-page calculators for Korean small businesses and freelancers, plus the hub
page that presents them. Every tool is **one HTML file with no build step**: no CDN, no
webfont, no image request, no analytics. Open the file, it works — offline, on a phone.

`index.html` is the hub. The 14 tools in the root folder are byte-identical copies of
`demos/`, which is the source of truth (`tools/build_portfolio_site.py` keeps them in sync).

| # | Tool | What it answers |
|---|---|---|
| 01 | `01-store-margin-calculator.html` | Store margin, break-even ROAS, price for a target margin |
| 02 | `02-freelancer-net-income-calculator.html` | Take-home after 3.3% withholding + platform fee, and the invoice price that gets you a target net |
| 03 | `03-service-instant-quote-calculator.html` | Area / options / urgency → a printable quote |
| 04 | `04-competitor-research-sample.html` | Sample market-research report: six collaboration SaaS plans normalised to 10 seats |
| 05 | `05-vat-tax-reserve-calculator.html` | Monthly reserve for VAT + income tax, and the cash you can actually spend |
| 06 | `06-delivery-margin-pricing-calculator.html` | Per-order payout through delivery apps, real margin, price for a target margin |
| 07 | `07-jeonse-vs-wolse-calculator.html` | Jeonse vs monthly rent: real monthly housing cost, total over the term, break-even loan rate |
| 08 | `08-severance-unemployment-calculator.html` | Severance, unused leave, severance income tax, 2026 job-seeking benefits, early re-employment allowance |
| 09 | `09-year-end-tax-settlement-simulator.html` | 2026 year-end settlement: refund or extra payment, credits, local income tax |
| 10 | `10-indemnity-insurance-claim-calculator.html` | Claim now vs premium increase next year under 4th-generation medical insurance |
| 11 | `11-freelancer-tax-health-simulator.html` | 3.3% withholding vs comprehensive income tax + health insurance, net side by side |
| 12 | `12-gift-tax-marriage-simulator.html` | 2026 gift tax with marriage/childbirth deductions, 10-year aggregation, split over years |
| 13 | `13-housing-loan-limit-simulator.html` | 2026 mortgage and jeonse loan limits across 11 products (LTV/DTI, rates, repayment) |
| 14 | `14-retirement-pension-irp-simulator.html` | Lump sum vs pension from DC/DB/IRP: after-tax totals, 30/40/50% reduction, pension limit |

Korean UI, KRW, and the 2026 Korean tax/loan rules baked in as constants with the
effective date written next to each one. Each page ends with a plain-language disclaimer
that the numbers are estimates, not tax advice.

## Stack

Plain HTML, CSS and JavaScript in one file per tool — no framework, no bundler, no
dependency, no build step. Python (standard library only) is used by the two helper
scripts in `tools/` and `tests/`.

## Why it is built this way

- **One file.** A client can be sent a single attachment, or open it from a USB stick.
  Nothing to install, nothing to host, nothing to break when a CDN goes down.
- **No network calls at all.** No `fetch`, no XHR, no `<link>`, no images, no fonts.
  Icons are inline SVG. The calculators work on a subway.
- **Numbers are re-derived in the page, not hardcoded.** Rates and brackets live in one
  constants block per file so a rule change is a one-line edit.
- **Print-ready.** Each tool has an A4 print stylesheet, because the output usually ends
  up as a PDF for a client or an accountant.

## Run it locally

```bash
# just open the hub
open index.html            # macOS   (start: index.html on Windows)

# or serve the folder, which is what GitHub Pages will do
python3 -m http.server 8000
# → http://localhost:8000/
```

No dependencies. Python is only used by the two helper scripts below.

## Check it

```bash
python3 tests/check_tools.py        # portable: structure, isolation, links, copies
python3 tools/build_portfolio_site.py --check   # are the root copies still identical to demos/?
```

`tests/check_tools.py` verifies, for all 15 pages: single file, no external request of any
kind, exactly one inline `<script>`, `lang="ko"`, viewport and color-scheme meta, no email
address or phone number, and that every card in the hub points at a file that exists.
It runs on the standard library alone and needs no browser.

## Deploy (optional)

Static hosting is enough — there is no backend.

- **GitHub Pages**: Settings → Pages → Source: *Deploy from a branch* → `main` / `/ (root)`.
  The hub becomes the site root and the relative links keep working as-is.
- **Cloudflare Pages**: connect the repo, build command empty, output directory `/`.

Either way, upload the folder as it is. Do not "optimise" the HTML through a bundler: the
point of these files is that they are self-contained.

## Editing

`demos/` is the source. Edit there, then:

```bash
python3 tools/build_portfolio_site.py          # copy demos/ → root + verify hashes
python3 tools/build_portfolio_site.py --check  # verify only
```

`demos/data/collab-pricing-2026-12-14.json` is the number ledger behind tool 04: six public
plan prices, the FX rate used, and the source URL and read date for each. The report page
and the ledger are meant to be checked against each other.

## License

No license file is included, which means all rights are reserved by default. If this repo
is published publicly and you want others to reuse the code, add a `LICENSE` first — MIT
if reuse is fine, or keep the repository private if the calculators are the product.

The tax, insurance and loan figures come from public 2026 Korean rules and are reproduced
as estimates with sources in each file. They are not tax or legal advice, and rules change:
re-check the constants against the official source before relying on a number.
