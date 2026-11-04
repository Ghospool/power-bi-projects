"""Robustness checks: alternative age cutoffs, periods, placebo, unemployment, clustered SEs, outliers.
Output: outputs/robustness_results.csv"""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data/processed"; (ROOT / "outputs").mkdir(exist_ok=True)

age = pd.read_csv(P / "cps_occ_year_age.csv")
cov = pd.read_csv(P / "analysis_table.csv")[["OCC2010", "automation_share", "observed_exposure", "job_zone",
                                             "collaboration_learning_pct", "usage_pct"]]
x = pd.read_excel(ROOT / "data/raw/crosswalks/2010-occ-codes-with-crosswalk-from-2002-2011.xls",
                  sheet_name="2010OccCodeList", header=None).iloc[:, 1:4]
x.columns = ["t", "cen", "soc"]
x = x[x.cen.astype(str).str.match(r"^\d{4}$")]
cov = cov.merge(pd.DataFrame({"OCC2010": x.cen.astype(int), "grp": x.soc.astype(str).str[:2]}), on="OCC2010", how="left")
cov["grp"] = cov.grp.fillna("NA")

def z(s): return (s - s.mean()) / s.std()

def shares(entry_max, years, status="emp"):
    d = age[(age.YEAR.isin(years)) & (age.status == status) & (age.AGE >= 22)].copy()
    d["g"] = np.where(d.AGE <= entry_max, "e", "x")
    g = d.pivot_table(index="OCC2010", columns="g", values=["w", "n"], aggfunc="sum", fill_value=0)
    g.columns = [f"{a}_{b}" for a, b in g.columns]
    return g

def build(entry_max, base, rec, nmin=(100, 60)):
    b = shares(entry_max, base); r = shares(entry_max, rec)
    j = b.join(r, lsuffix="_b", rsuffix="_r", how="inner")
    j = j[(j.n_e_b >= nmin[0]) & (j.n_e_r >= nmin[1])]
    j["sb"] = j.w_e_b / (j.w_e_b + j.w_x_b); j["sr"] = j.w_e_r / (j.w_e_r + j.w_x_r)
    j["y"] = j.sb.rsub(j.sr)
    j["wt"] = j.w_e_b + j.w_x_b
    return j.reset_index().merge(cov, on="OCC2010", how="inner")

def unemp(entry_max, base, rec):
    out = {}
    for lab, yrs in [("b", base), ("r", rec)]:
        e = age[(age.YEAR.isin(yrs)) & (age.AGE.between(22, entry_max))]
        t = e.pivot_table(index="OCC2010", columns="status", values="w", aggfunc="sum", fill_value=0)
        nn = e.groupby("OCC2010").n.sum()
        out[lab] = (t.unemp / (t.unemp + t.emp)).rename(lab).to_frame().join(nn.rename("n" + lab))
    j = out["b"].join(out["r"], how="inner")
    j = j[(j.nb >= 150) & (j.nr >= 100)]
    j["y"] = j.r - j.b
    wt = age[(age.YEAR.isin(base)) & (age.status == "emp")].groupby("OCC2010").w.sum().rename("wt")
    return j.join(wt).reset_index().merge(cov, on="OCC2010", how="inner")

def reg(d, regs, weighted=True, ycol="y"):
    d = d.dropna(subset=[ycol] + regs).copy()
    X = np.column_stack([np.ones(len(d))] + [z(d[c]).values for c in regs])
    y = d[ycol].values
    w = (d.wt / d.wt.mean()).values if weighted else np.ones(len(d))
    sw = np.sqrt(w)
    b, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    e = (y - X @ b) * sw; Xw = X * sw[:, None]
    A = np.linalg.inv(Xw.T @ Xw)
    meat = np.zeros((X.shape[1], X.shape[1]))
    for gname, idx in d.reset_index(drop=True).groupby("grp").groups.items():
        s = (Xw[idx].T @ e[idx]); meat += np.outer(s, s)
    G = d.grp.nunique(); k = X.shape[1]; n = len(d)
    V = A @ meat @ A * (G / (G - 1)) * ((n - 1) / (n - k))
    se = np.sqrt(np.diag(V))
    return pd.DataFrame({"var": ["const"] + regs, "coef": b, "se": se, "t": b / se}).iloc[1:], n, G

specs = []
def run(label, d, regs=("observed_exposure", "automation_share"), weighted=True, ycol="y"):
    r, n, G = reg(d, list(regs), weighted, ycol)
    for _, row in r.iterrows():
        specs.append({"spec": label, "var": row["var"], "coef": row.coef, "se": row.se, "t": row.t, "n_occ": n, "clusters": G})

B, R = range(2015, 2020), range(2023, 2026)
# Baseline
base = build(25, B, R)
run("1 baseline (22-25, 2015-19 vs 2023-25)", base)
run("1b + job zone control", base, ("observed_exposure", "automation_share", "job_zone"))
run("1c exposure only", base, ("observed_exposure",))
run("1d automation only", base, ("automation_share",))
run("1e unweighted", base, weighted=False)
# drop 5 largest occupations
big = base.nlargest(5, "wt").OCC2010
run("1f drop 5 largest occupations", base[~base.OCC2010.isin(big)])
# winsorize outcome
bw = base.copy(); lo, hi = bw.y.quantile([.05, .95]); bw["y"] = bw.y.clip(lo, hi)
run("1g outcome winsorized 5/95", bw)
# alternative age cutoffs
for em in (24, 27):
    run(f"2 entry age 22-{em}", build(em, B, R))
# alternative periods
run("3 recent = 2022-25", build(25, B, range(2022, 2026)))
run("3b recent = 2025 only", build(25, B, [2025], nmin=(100, 30)))
run("3c baseline = 2015-19, recent = 2024-25", build(25, B, range(2024, 2026), nmin=(100, 40)))
# placebo: pre-period trend
run("4 PLACEBO 2015-16 vs 2018-19", build(25, range(2015, 2017), range(2018, 2020), nmin=(60, 60)))
# unemployment of young workers by occupation (higher = worse)
u = unemp(25, B, R)
run("5 outcome: change in unemployment rate, age 22-25", u)
# exposure tiers
tier = base.dropna(subset=["observed_exposure"]).copy()
tier["tier"] = pd.qcut(tier.observed_exposure, 3, labels=["low", "mid", "high"])
t = tier.groupby("tier", observed=True).apply(lambda g: np.average(g.y, weights=g.wt) * 100, include_groups=False)

res = pd.DataFrame(specs)
res.to_csv(ROOT / "outputs/robustness_results.csv", index=False)
pd.set_option("display.width", 200)
print(res.round(4).to_string(index=False))
print("\nChange in entry share (pts) by exposure tier:\n", t.round(2).to_string())
