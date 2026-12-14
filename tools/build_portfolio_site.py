#!/usr/bin/env python3
"""portfolio-site/ 를 배포 가능한 상태로 동기화한다.

- 원본(source of truth)은 demos/ 이다. portfolio-site/ 는 그 사본 + 허브(index.html)다.
- 이 스크립트를 돌리면 demos/ 의 HTML 14개가 portfolio-site/ 로 복사되고,
  복사본이 원본과 바이트 단위로 같은지 다시 확인한다.
- index.html 이 폴더 최상단에 있고, 링크는 전부 같은 폴더 안의 상대 경로다.
- **이 스크립트는 로컬 동기화만 한다. 외부 호스팅 업로드는 하지 않는다.**

사용:
    python3 tools/build_portfolio_site.py
    python3 tools/build_portfolio_site.py --check   # 복사 없이 비교만
"""

from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "demos"
DST = ROOT                              # 저장소 루트가 곧 사이트 루트

FILES = [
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


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    check_only = "--check" in sys.argv[1:]
    if not SRC.is_dir():
        print(f"FAIL  원본 폴더가 없습니다: {SRC}")
        return 1
    DST.mkdir(parents=True, exist_ok=True)

    missing = [f for f in FILES if not (SRC / f).is_file()]
    if missing:
        print("FAIL  demos/ 에 없는 파일: " + ", ".join(missing))
        return 1

    if not (DST / "index.html").is_file():
        print("FAIL  허브 페이지가 없습니다: index.html")
        return 1

    copied, same, diff = 0, 0, []
    for name in FILES:
        src, dst = SRC / name, DST / name
        if check_only:
            if dst.is_file() and sha(src) == sha(dst):
                same += 1
            else:
                diff.append(name)
            continue
        shutil.copyfile(src, dst)
        copied += 1
        if sha(src) != sha(dst):
            diff.append(name)

    if check_only:
        print(f"CHECK  원본 {len(FILES)}개 · 동일 {same} · 불일치 {len(diff)}")
    else:
        print(f"COPY   {copied}개 복사 · 사본 검증 불일치 {len(diff)}")

    total = sum((SRC / f).stat().st_size for f in FILES)
    print(f"SIZE   demos/ {len(FILES)}개 합계 {total/1024:.1f} KB")
    if diff:
        print("FAIL  불일치: " + ", ".join(diff))
        return 1
    print("PASS   portfolio-site/ 가 demos/ 와 동일합니다 · 로컬 폴더 준비 완료")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
