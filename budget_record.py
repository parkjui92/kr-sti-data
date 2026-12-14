"""Reconcile a manually transcribed annual budget row across public tables."""
import argparse
import csv
import json
from pathlib import Path
import re

KEY = ("year","agency","program_code","program","account")
UNITS = {"원":1, "천원":1000, "백만원":10**6, "억원":10**8}


def reconcile(rows):
    if not rows:
        raise ValueError("예산 근거가 없습니다")
    key = {k:rows[0][k] for k in KEY}
    if not all(v.strip() for v in key.values()) or not re.fullmatch(r"[0-9]{4}-[0-9]{3}",key["program_code"]):
        raise ValueError("부처·회계·사업코드 확인 필요")
    if not re.fullmatch(r"[0-9]{4}",key["year"]):
        raise ValueError("회계연도 확인 필요")
    values = set()
    sources = []
    for row in rows:
        if any(row[k] != v for k,v in key.items()):
            raise ValueError("서로 다른 사업·회계·연도")
        if not row["locator"].strip() or not row["url"].startswith("https://"):
            raise ValueError("근거 주소와 위치 필요")
        if row["unit"] not in UNITS or not re.fullmatch("[0-9]+",row["amount"]):
            raise ValueError("정수 예산과 단위 필요")
        values.add(int(row["amount"])*UNITS[row["unit"]])
        sources.append({k:row[k] for k in ("locator","url","amount","unit")})
    state = "conflict" if len(values)>1 else (
        "consistent" if len({s["url"].split("#")[0] for s in sources})>1 else "single_source")
    return dict(key,year=int(key["year"]),schema="kr-sti/budget@1",sources=sources,
                status=state, amount_krw=next(iter(values)) if state=="consistent" else None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path)
    args = p.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig",newline="") as f:
            print(json.dumps(reconcile(list(csv.DictReader(f))),ensure_ascii=False,indent=2))
    except (KeyError,AttributeError,ValueError,OSError,csv.Error) as e:
        p.error(str(e))
