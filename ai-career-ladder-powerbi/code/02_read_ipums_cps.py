"""Read the IPUMS CPS fixed-width extract (positions taken from cps_00001.xml, the DDI codebook).
Keeps 2015+, ages 18-40. Output: data/processed/cps_clean.csv.gz
Column positions (1-based, inclusive) from the DDI:
YEAR 1-4, MONTH 10-11, ASECFLAG 36, WTFINL 51-64 (4 implied decimals), CPSIDP 65-78,
AGE 105-106, SEX 107, EMPSTAT 108-109, LABFORCE 110, OCC2010 111-114, DURUNEMP 115-117, EDUC 118-120
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/raw/IPMUS CPS Data/cps_00001.dat"
OUT = ROOT / "data/processed"; OUT.mkdir(parents=True, exist_ok=True)

import csv, gzip

cols = ["YEAR", "MONTH", "ASECFLAG", "WTFINL", "CPSIDP", "AGE", "SEX",
        "EMPSTAT", "LABFORCE", "OCC2010", "DURUNEMP", "EDUC"]
n = 0
with open(SRC) as f, gzip.open(OUT / "cps_clean.csv.gz", "wt", newline="") as g:
    w = csv.writer(g)
    w.writerow(cols)
    for line in f:
        if int(line[0:4]) < 2015:
            continue
        age = int(line[104:106])
        if not line[50:64].strip():
            continue  # ASEC-only rows carry no basic monthly weight
        if 18 <= age <= 40:
            w.writerow([int(line[0:4]), int(line[9:11]), line[35].strip(),
                        int(line[50:64]) / 10_000, line[64:78], age, int(line[106]),
                        int(line[107:109]), int(line[109]), int(line[110:114]),
                        int(line[114:117]), int(line[117:120])])
            n += 1
print(n, "rows written")
