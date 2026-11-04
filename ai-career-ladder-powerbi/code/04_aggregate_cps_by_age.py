"""Aggregate CPS by year x occupation x single year of age x status (employed / unemployed).
Output: data/processed/cps_occ_year_age.csv"""
from pathlib import Path
import numpy as np, pandas as pd
P = Path(__file__).resolve().parent.parent / "data/processed"
parts = []
for ch in pd.read_csv(P / "cps_clean.csv.gz", chunksize=500_000,
                      usecols=["YEAR", "AGE", "EMPSTAT", "OCC2010", "WTFINL"]):
    ch = ch[ch.EMPSTAT.isin([10, 12, 20, 21, 22]) & (ch.OCC2010 < 9000)]
    ch["status"] = np.where(ch.EMPSTAT.isin([10, 12]), "emp", "unemp")
    parts.append(ch.groupby(["YEAR", "OCC2010", "AGE", "status"]).agg(w=("WTFINL", "sum"), n=("WTFINL", "size")).reset_index())
out = pd.concat(parts).groupby(["YEAR", "OCC2010", "AGE", "status"]).sum().reset_index()
out.to_csv(P / "cps_occ_year_age.csv", index=False)
print(out.shape)
