#!/usr/bin/env python3
"""Check the 14 calculators and the hub: structure, isolation, links, copies.

    python3 tests/check_tools.py

Standard library only, no browser, no network. Exit code 0 = every check passed.

What "clean" means here
  - one file: no <link>, no external <script src>, no @import, no url(http...), no <img>,
    no <iframe>, no fetch/XHR/sendBeacon, no storage API
  - no absolute URL of any kind other than the SVG namespace
  - no personal contact data: no e-mail address, no phone number, no resident number
  - Korean UI shell: lang="ko", viewport meta, color-scheme, one print stylesheet
  - the root copies are byte-identical to demos/, and every hub card points at a file
    that exists
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "demos"

TOOLS = [
    "01-store-margin-calculator.html",
    "02-freelancer-net-income-calculator.html",
    "03-service-instant-quote-calculator.html",
    "04-competitor-research-sample.html",
    "05-vat-tax-reserve-calculator.html",
    "06-delivery-margin-pricing-calculator.html",
    "07-jeonse-vs-wolse-calculator.html",
    "08-severance-unemployment-calculator.html",
    "09-year-end-tax-settlement-simulator.html",
    "10-indemnity-insurance-claim-calculator.html",
    "11-freelancer-tax-health-simulator.html",
    "12-gift-tax-marriage-simulator.html",
    "13-housing-loan-limit-simulator.html",
    "14-retirement-pension-irp-simulator.html",
]

# A single <script> block is fine; anything that reaches out of the file is not.
FORBIDDEN = [
    (r"<link\b", "<link> (external CSS/font/preload)"),
    (r"<script[^>]+\bsrc\s*=", "<script src=…>"),
    (r"@import", "CSS @import"),
    (r"url\(\s*['\"]?https?:", "url(http…)"),
    (r"\bsrc\s*=\s*['\"]https?:", "src=http…"),
    (r"<img\b", "<img> (external or embedded image)"),
    (r"<iframe\b", "<iframe>"),
    (r"\bfetch\s*\(", "fetch()"),
    (r"XMLHttpRequest", "XMLHttpRequest"),
    (r"sendBeacon", "navigator.sendBeacon"),
    (r"localStorage", "localStorage"),
    (r"sessionStorage", "sessionStorage"),
    (r"document\.cookie", "document.cookie"),
    (r"<meta[^>]+http-equiv=['\"]refresh", "meta refresh"),
]

PII = [
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "e-mail address"),
    (r"01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}", "Korean mobile number"),
    (r"\d{6}\s?-\s?[1-4]\d{6}", "Korean resident registration number"),
    (r"\+\s?82[\s-]?\d", "international phone number"),
]

SVG_NS = "http://www.w3.org/2000/svg"

checks = 0
fails: list[str] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    global checks
    checks += 1
    if not ok:
        fails.append(f"{name}{(' — ' + detail) if detail else ''}")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scan(name: str, raw: str) -> None:
    for pattern, label in FORBIDDEN:
        hits = re.findall(pattern, raw, re.I)
        check(not hits, f"{name}: no {label}", str(hits[:2]))

    # an absolute URL may only be a citation (href) — never something the page loads.
    # Remove the href values and the SVG namespace, then nothing should be left.
    stripped = raw.replace(SVG_NS, "")
    stripped = re.sub(r'href="https?://[^"]+"', "", stripped)
    urls = re.findall(r"https?://[^\s\"'<>)]+", stripped)
    check(not urls, f"{name}: absolute URL only as a citation link", str(urls[:3]))

    for pattern, label in PII:
        hits = [h for h in re.findall(pattern, raw) if h != "010-0000-0000"]
        check(not hits, f"{name}: no {label}", str(hits[:2]))


def check_tool(name: str) -> None:
    for base in (ROOT, DEMOS):
        path = base / name
        check(path.is_file(), f"{path.relative_to(ROOT)}: exists")
        if not path.is_file():
            return
        raw = path.read_text(encoding="utf-8")
        check(len(raw.encode()) > 25_000, f"{path.relative_to(ROOT)}: > 25 KB",
              f"{len(raw.encode()):,} bytes")
        check(raw.count("<script") == 1, f"{path.relative_to(ROOT)}: exactly one <script>",
              str(raw.count("<script")))
        check('lang="ko"' in raw, f"{path.relative_to(ROOT)}: lang=ko")
        check('name="viewport"' in raw, f"{path.relative_to(ROOT)}: viewport meta")
        check("color-scheme" in raw, f"{path.relative_to(ROOT)}: color-scheme")
        check("@page" in raw or "@media print" in raw,
              f"{path.relative_to(ROOT)}: print stylesheet")
        check(raw.count("<h1") == 1, f"{path.relative_to(ROOT)}: exactly one <h1>",
              str(raw.count("<h1")))
        scan(str(path.relative_to(ROOT)), raw)

    a, b = ROOT / name, DEMOS / name
    if a.is_file() and b.is_file():
        check(sha(a) == sha(b), f"{name}: root copy identical to demos/")


def check_hub() -> None:
    hub = ROOT / "index.html"
    check(hub.is_file(), "index.html: exists")
    if not hub.is_file():
        return
    raw = hub.read_text(encoding="utf-8")
    check('lang="ko"' in raw, "index.html: lang=ko")
    check(raw.count("<h1") == 1, "index.html: exactly one <h1>")
    check('name="viewport"' in raw, "index.html: viewport meta")
    scan("index.html", raw)

    linked = set(re.findall(r'href="(\d\d-[^"]+\.html)"', raw))
    check(linked == set(TOOLS), "index.html: links exactly the 14 tools",
          f"missing={sorted(set(TOOLS) - linked)} extra={sorted(linked - set(TOOLS))}")
    for target in sorted(linked):
        check((ROOT / target).is_file(), f"index.html: target exists — {target}")

    anchors = {a for a in re.findall(r'href="#([^"]+)"', raw) if a}
    ids = set(re.findall(r'\bid="([^"]+)"', raw))
    missing = sorted(anchors - ids)
    check(not missing, "index.html: every in-page anchor resolves", str(missing[:5]))

    # the ledger behind tool 04 must still be there
    ledger = DEMOS / "data" / "collab-pricing-2026-12-14.json"
    check(ledger.is_file(), "demos/data: pricing ledger present")


def main() -> int:
    print(f"checking {ROOT}")
    for name in TOOLS:
        check_tool(name)
    check_hub()

    print(f"{checks} checks, {len(fails)} failed")
    for f in fails:
        print("  FAIL", f)
    if fails:
        return 1
    print("PASS — 14 single-file tools + hub: isolated, linked, and in sync with demos/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
