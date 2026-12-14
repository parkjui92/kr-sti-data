"""Local NTIS export. Emit only an allowlist of fields for a specified grant/year."""
import csv
import json
from pathlib import Path
import re
import unicodedata

COLUMNS = [
    ("기준년도","부처명","사업명","과제고유번호","(기관)세부과제번호"),
    ("base_year","ministry","program","project_id","agency_project_no"),
]


def normalize(value):
    key = unicodedata.normalize("NFKC",value.strip()).upper()
    key = re.sub(r"^NRF[-‐‑– ]","",key)
    if not re.fullmatch(r"(?:19|20)[0-9]{2}[A-Z][A-Z0-9]{8,17}",key):
        raise ValueError("NRF 세부과제번호 형식 확인 필요")
    return key


def lookup(path, year, grant):
    key = normalize(grant)
    hits = {}
    count = 0
    with path.open(encoding="utf-8-sig",newline="") as file:
        data = csv.DictReader(file)
        fields = data.fieldnames or []
        columns = [c for c in COLUMNS if set(c)<=set(fields)]
        if len(fields)!=len(set(fields)) or len(columns)!=1:
            raise ValueError("NTIS 열 이름 누락·중복 또는 혼용")
        yr,agency,program,uid,code = columns[0]
        for row in data:
            count+=1
            if None in row or None in row.values():
                raise ValueError(f"열 수 오류 · {data.line_num}행")
            if row[yr].strip()!=str(year):
                continue
            try:
                current = normalize(row[code])
            except ValueError:
                continue
            if current!=key:
                continue
            item=(row[agency].strip(),row[program].strip(),row[uid].strip())
            if not all(item):
                raise ValueError("해당 번호의 부처·사업·과제 식별자 누락")
            hits.setdefault(item,data.line_num)
    result = dict(schema="kr-sti/ntis-local@1",year=year,grant=key,
                  status="unique" if len(hits)==1 else "ambiguous" if hits else "not_in_export",
                  scanned=count,matches=len(hits))
    if len(hits)==1:
        (agency,program,_),line = next(iter(hits.items()))
        result.update(agency=agency,program=program,line=line)
    return result


def cli(args):
    try:
        print(json.dumps(lookup(Path(args.csv),args.year,args.grant),ensure_ascii=False,indent=2))
    except (OSError,ValueError,csv.Error) as e:
        raise SystemExit(str(e))
