"""Entry-level employment share by occupation, change over time, merged with AI-usage measures.
Inputs: cps_clean.csv.gz, occupation_table.csv, Census 2010 occupation crosswalk
Outputs: data/processed/cps_occ_year.csv, data/processed/analysis_table.csv
"""
import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data/processed"

# ---- 1. Census OCC2010 -> SOC 2010 pattern -> O*NET occupations
x = pd.read_excel(ROOT / "data/raw/crosswalks/2010-occ-codes-with-crosswalk-from-2002-2011.xls",
                  sheet_name="2010OccCodeList", header=None).iloc[:, 1:4]
x.columns = ["title", "cen", "soc"]
x = x[x.cen.astype(str).str.match(r"^\d{4}$")].copy()
x["cen"] = x.cen.astype(int)
x["soc"] = x.soc.astype(str).str.strip()

def prefix(s):
    s = s.upper()
    if not re.match(r"^\d\d-\d{3}[\dX]", s[:7]):
        return None
    s = s[:7]
    s = s.split("X")[0] if "X" in s else s
    if s.endswith("0") and len(s) == 7:
        s = s[:-1]  # broad group, e.g. 11-2020 -> 11-202
    return s

x["pref"] = x.soc.map(prefix)
x = x.dropna(subset=["pref"])

occ = pd.read_csv(P / "occupation_table.csv")
occ["soc6"] = occ.onet_soc.str[:7]
num = ["pct", "automation_share", "collaboration_learning_pct", "human_education_years_mean",
       "job_zone", "observed_exposure", "ai_autonomy_mean"]

rows = []
for _, r in x.iterrows():
    m = occ[occ.soc6.str.startswith(r.pref)]
    if len(m):
        w = m.pct.clip(lower=0.001)
        d = {c: np.average(m[c].fillna(m[c].mean()), weights=w) if m[c].notna().any() else np.nan for c in num}
        d["usage_pct"] = m.pct.sum()
        d["n_onet"] = len(m)
        d["cen"] = r.cen
        d["title"] = r.title
        rows.append(d)
xw = pd.DataFrame(rows)
print("Census occupations matched to AI/O*NET data:", len(xw), "of", len(x))

# ---- 2. CPS: weighted employment by year x occupation x age group (chunked)
parts = []
for ch in pd.read_csv(P / "cps_clean.csv.gz", chunksize=500_000,
                      usecols=["YEAR", "AGE", "EMPSTAT", "OCC2010", "WTFINL"]):
    ch = ch[ch.EMPSTAT.isin([10, 12]) & (ch.OCC2010 < 9000) & (ch.AGE >= 22)]
    ch["grp"] = np.where(ch.AGE <= 25, "entry", "exp")
    parts.append(ch.groupby(["YEAR", "OCC2010", "grp"]).agg(w=("WTFINL", "sum"), n=("WTFINL", "size")).reset_index())
cps = pd.concat(parts).groupby(["YEAR", "OCC2010", "grp"]).sum().reset_index()
cps = cps.pivot_table(index=["YEAR", "OCC2010"], columns="grp", values=["w", "n"], fill_value=0)
cps.columns = [f"{a}_{b}" for a, b in cps.columns]
cps = cps.reset_index()
cps["entry_share"] = cps.w_entry / (cps.w_entry + cps.w_exp)
cps.to_csv(P / "cps_occ_year.csv", index=False)

# ---- 3. Baseline (2015-19) vs recent (2023-25)
def period(df, years):
    g = df[df.YEAR.isin(years)].groupby("OCC2010")[["w_entry", "w_exp", "n_entry", "n_exp"]].sum()
    g["share"] = g.w_entry / (g.w_entry + g.w_exp)
    return g
b = period(cps, range(2015, 2020)); r = period(cps, range(2023, 2026))
a = b.join(r, lsuffix="_b", rsuffix="_r", how="inner").reset_index()
a["d_share"] = a.share_r - a.share_b
a["log_entry_ratio"] = np.log(a.w_entry_r / a.w_entry_b)
a["log_exp_ratio"] = np.log(a.w_exp_r / a.w_exp_b)
a["d_log_entry_vs_exp"] = a.log_entry_ratio - a.log_exp_ratio
a = a[(a.n_entry_b >= 100) & (a.n_entry_r >= 60)]  # drop thin cells
a = a.merge(xw, left_on="OCC2010", right_on="cen", how="inner")
a.to_csv(P / "analysis_table.csv", index=False)
print(len(a), "occupations in analysis table")
