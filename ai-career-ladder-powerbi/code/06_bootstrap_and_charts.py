"""Wild cluster bootstrap (Webb weights, null imposed) for the baseline spec, plus charts.
Outputs: outputs/bootstrap_results.csv, outputs/fig_*.png"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
src = (ROOT / "code/05_robustness.py").read_text().split("specs = []")[0]
exec(src)  # reuse build(), reg(), z(), cov, age

B, R = range(2015, 2020), range(2023, 2026)
d = build(25, B, R).dropna(subset=["y", "observed_exposure", "automation_share"]).reset_index(drop=True)
regs = ["observed_exposure", "automation_share"]
X = np.column_stack([np.ones(len(d))] + [z(d[c]).values for c in regs])
y = d.y.values; w = (d.wt / d.wt.mean()).values; sw = np.sqrt(w)
grp = d.grp.values; groups = pd.Series(range(len(d))).groupby(grp).apply(list).to_dict()

def fit(Xm, ym):
    Xw = Xm * sw[:, None]; yw = ym * sw
    b = np.linalg.lstsq(Xw, yw, rcond=None)[0]
    e = yw - Xw @ b; A = np.linalg.inv(Xw.T @ Xw)
    meat = sum(np.outer(Xw[i].T @ e[i], Xw[i].T @ e[i]) for i in groups.values())
    G = len(groups); V = A @ meat @ A * (G / (G - 1)) * ((len(ym) - 1) / (len(ym) - Xm.shape[1]))
    return b, np.sqrt(np.diag(V))

rng = np.random.default_rng(42)
webb = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
b0, se0 = fit(X, y); t0 = b0 / se0
rows = []
for j, name in [(1, "observed_exposure"), (2, "automation_share")]:
    Xr = np.delete(X, j, axis=1)  # restricted model, null imposed
    br, _ = fit(Xr, y)
    resid = y - Xr @ br; fitted = Xr @ br
    ts = []
    for _ in range(4999):
        wts = np.empty(len(d))
        draw = rng.choice(webb, size=len(groups))
        for k, idx in enumerate(groups.values()):
            wts[idx] = draw[k]
        yb = fitted + resid * wts
        bb, sb = fit(X, yb)
        ts.append(bb[j] / sb[j])
    ts = np.array(ts)
    p = (np.abs(ts) >= abs(t0[j])).mean()
    rows.append({"variable": name, "coef_per_sd": b0[j], "cluster_se": se0[j], "t": t0[j], "wild_bootstrap_p": p, "clusters": len(groups), "n_occ": len(d)})
bt = pd.DataFrame(rows); bt.to_csv(OUT / "bootstrap_results.csv", index=False); print(bt.round(4).to_string(index=False))

# ---------- Charts
NAVY, RED, GREY = "#1F3A5F", "#C0392B", "#8A8F98"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# 1. entry-share change by exposure tier
d["tier"] = pd.qcut(d.observed_exposure, 3, labels=["Least exposed", "Middle", "Most exposed"])
tv = d.groupby("tier", observed=True).apply(lambda g: np.average(g.y, weights=g.wt) * 100, include_groups=False)
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.bar(tv.index.astype(str), tv.values, color=[GREY, GREY, RED])
for i, v in enumerate(tv.values): ax.text(i, v + (0.04 if v >= 0 else -0.04), f"{v:+.2f}", ha="center", va="bottom" if v >= 0 else "top", fontweight="bold")
ax.axhline(0, color="black", lw=.8); ax.set_ylabel("Change in entry-level share (pct. points)"); ax.set_ylim(-1.45, .5); ax.tick_params(axis="x", pad=8)
ax.set_title("Where AI does more of the work, fewer young workers are employed", loc="left", fontsize=11)
fig.text(.01, .01, "Ages 22-25 share of employed 22-40, 2023-25 vs 2015-19. US CPS (IPUMS); Anthropic Economic Index.", fontsize=7, color=GREY)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "fig_exposure_tiers.png", dpi=200); plt.close()

# 2. scatter
fig, ax = plt.subplots(figsize=(6.5, 4.4))
ax.scatter(d.observed_exposure, d.y * 100, s=d.wt / d.wt.max() * 400 + 8, alpha=.5, color=NAVY, edgecolor="white")
m, c = np.polyfit(d.observed_exposure, d.y * 100, 1, w=np.sqrt(d.wt)); xs = np.linspace(0, d.observed_exposure.max(), 50)
ax.plot(xs, m * xs + c, color=RED, lw=2)
ax.axhline(0, color="black", lw=.6); ax.set_xlabel("AI observed exposure of occupation"); ax.set_ylabel("Change in entry-level share (pts)")
ax.set_title("Exposure and the entry-level squeeze, by occupation", loc="left", fontsize=11)
fig.text(.01, .01, "Bubble size = baseline employment. Line = employment-weighted fit.", fontsize=7, color=GREY)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "fig_scatter.png", dpi=200); plt.close()

# 3. coefficient plot across specifications
res = pd.read_csv(OUT / "robustness_results.csv")
e = res[res["var"] == "observed_exposure"].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8.5, 5))
yy = np.arange(len(e))[::-1]
col = [RED if "PLACEBO" in s else NAVY for s in e.spec]
ax.errorbar(e.coef * 100, yy, xerr=1.96 * e.se * 100, fmt="none", ecolor=GREY, capsize=3)
ax.scatter(e.coef * 100, yy, color=col, zorder=3)
ax.axvline(0, color="black", lw=.8); ax.set_yticks(yy); ax.set_yticklabels(e.spec, fontsize=8)
ax.set_xlabel("Effect of +1 SD exposure on entry-level share (pts), 95% CI")
ax.set_title("The exposure result across specifications (red = placebo)", loc="right", fontsize=11)
fig.tight_layout(); fig.savefig(OUT / "fig_robustness.png", dpi=200); plt.close()
print("charts saved")
