"""Canada corroboration: AI use by industry (CSBC 2026, table 33-10-1167-01) vs change in the
youth (15-24) share of employment by industry (LFS table 14-10-0023-01).
Outputs: outputs/canada_results.csv, outputs/fig_canada.png"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "data/raw/statcan"; OUT = ROOT / "outputs"

# ---- AI use by industry
a = pd.read_csv(S / "33101167.csv", low_memory=False)
a.columns = [c if i not in (3, 4) else ("bc" if i == 3 else "q") for i, c in enumerate(a.columns)]
a = a[(a.GEO == "Canada") & a.q.str.startswith("Yes")][["bc", "VALUE"]].set_index("bc").VALUE
ai = {
    "Agriculture, forestry and fishing": [a["Agriculture, forestry, fishing and hunting [11]"]],
    "Mining and oil and gas": [a["Mining, quarrying, and oil and gas extraction [21]"]],
    "Construction": [a["Construction [23]"]], "Manufacturing": [a["Manufacturing [31-33]"]],
    "Wholesale trade": [a["Wholesale trade [41]"]], "Retail trade": [a["Retail trade [44-45]"]],
    "Transportation and warehousing": [a["Transportation and warehousing [48-49]"]],
    "Information, culture and recreation": [a["Information and cultural industries [51]"], a["Arts, entertainment and recreation [71]"]],
    "Finance and insurance": [a["Finance and insurance [52]"]],
    "Real estate and rental": [a["Real estate and rental and leasing [53]"]],
    "Professional, scientific and technical": [a["Professional, scientific and technical services [54]"]],
    "Business, building and support services": [a["Administrative and support, waste management and remediation services [56]"]],
    "Health care and social assistance": [a["Health care and social assistance [62]"]],
    "Accommodation and food": [a["Accommodation and food services [72]"]],
    "Other services": [a["Other services (except public administration) [81]"]],
}
ai = pd.Series({k: np.mean(v) for k, v in ai.items()}, name="ai_use")

# ---- LFS employment by industry and age
d = pd.read_csv(S / "14100023.csv", usecols=["REF_DATE", "GEO", "Labour force characteristics",
                "North American Industry Classification System (NAICS)", "Gender", "Age group", "VALUE"])
d.columns = ["year", "geo", "lf", "naics", "gender", "age", "v"]
d = d[(d.geo == "Canada") & (d.lf == "Employment") & (d.gender == "Total - Gender") & (d.year >= 2015)]
m = {
    "Agriculture, forestry and fishing": ["Agriculture [111-112, 1100, 1151-1152]",
        "Forestry and logging and support activities for forestry [113, 1153]", "Fishing, hunting and trapping [114]"],
    "Mining and oil and gas": ["Mining, quarrying, and oil and gas extraction [21, 2100]"],
    "Construction": ["Construction [23]"], "Manufacturing": ["Manufacturing [31-33]"],
    "Wholesale trade": ["Wholesale trade [41]"], "Retail trade": ["Retail trade [44-45]"],
    "Transportation and warehousing": ["Transportation and warehousing [48-49]"],
    "Information, culture and recreation": ["Information, culture and recreation [51, 71]"],
    "Finance and insurance": ["Finance and insurance [52]"], "Real estate and rental": ["Real estate and rental and leasing [53]"],
    "Professional, scientific and technical": ["Professional, scientific and technical services [54]"],
    "Business, building and support services": ["Business, building and other support services [55, 56]"],
    "Health care and social assistance": ["Health care and social assistance [62]"],
    "Accommodation and food": ["Accommodation and food services [72]"], "Other services": ["Other services (except public administration) [81]"],
}
rows = []
for ind, codes in m.items():
    x = d[d.naics.isin(codes)].groupby(["year", "age"]).v.sum().unstack()
    x["share"] = x["15 to 24 years"] / x["15 years and over"]
    rows.append(x.assign(ind=ind).reset_index())
t = pd.concat(rows)

def change(base, rec):
    b = t[t.year.isin(base)].groupby("ind").agg(sb=("share", "mean"), eb=("15 years and over", "mean"))
    r = t[t.year.isin(rec)].groupby("ind").agg(sr=("share", "mean"))
    j = b.join(r); j["d"] = (j.sr - j.sb) * 100
    return j.join(ai)

def stats(j, label, rng=np.random.default_rng(1)):
    z = (j.ai_use - j.ai_use.mean()) / j.ai_use.std()
    w = j.eb / j.eb.mean()
    X = np.column_stack([np.ones(len(j)), z]); W = np.sqrt(w.values)
    b = np.linalg.lstsq(X * W[:, None], j.d.values * W, rcond=None)[0]
    bu = np.polyfit(z, j.d, 1)[0]
    ra = j.ai_use.rank().values; rd = j.d.rank().values
    rho = np.corrcoef(ra, rd)[0, 1]
    perm = [np.corrcoef(ra, rng.permutation(rd))[0, 1] for _ in range(9999)]
    p = (np.abs(perm) >= abs(rho) - 1e-12).mean()
    return {"spec": label, "n_industries": len(j), "coef_weighted_pts_per_sd": b[1], "coef_unweighted_pts_per_sd": bu,
            "spearman_rho": rho, "permutation_p": p}

res = [stats(change(range(2015, 2020), range(2023, 2026)), "2015-19 vs 2023-25"),
       stats(change(range(2015, 2020), range(2022, 2026)), "2015-19 vs 2022-25"),
       stats(change(range(2015, 2020), [2025]), "2015-19 vs 2025"),
       stats(change(range(2015, 2017), range(2018, 2020)), "PLACEBO 2015-16 vs 2018-19")]
j = change(range(2015, 2020), range(2023, 2026))
j2 = j.drop(index=["Accommodation and food", "Retail trade"])
res.append(stats(j2, "2015-19 vs 2023-25, excl. food and retail (student-heavy)"))
r = pd.DataFrame(res); r.to_csv(OUT / "canada_results.csv", index=False)
pd.set_option("display.width", 220); print(r.round(3).to_string(index=False))
print(j.sort_values("ai_use")[["ai_use", "sb", "sr", "d"]].round(3).to_string())

fig, ax = plt.subplots(figsize=(7.5, 5))
ax.scatter(j.ai_use, j.d, s=j.eb / j.eb.max() * 600 + 20, color="#1F3A5F", alpha=.6, edgecolor="white")
for k, v in j.iterrows(): ax.annotate(k.split(",")[0].split(" and ")[0], (v.ai_use, v.d), fontsize=7, xytext=(4, 4), textcoords="offset points")
mm, cc = np.polyfit(j.ai_use, j.d, 1, w=np.sqrt(j.eb)); xs = np.linspace(j.ai_use.min(), j.ai_use.max(), 20)
ax.plot(xs, mm * xs + cc, color="#C0392B", lw=2); ax.axhline(0, color="black", lw=.6)
ax.set_xlabel("Share of businesses using AI, 2026 (%)"); ax.set_ylabel("Change in youth (15-24) share of employment (pts)")
ax.set_title("Canada: AI use by industry vs youth employment share", loc="left", fontsize=11)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.text(.01, .01, "Youth share, 2023-25 vs 2015-19. Bubble = baseline employment. Statistics Canada tables 14-10-0023-01, 33-10-1167-01.", fontsize=6.5, color="#8A8F98")
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "fig_canada.png", dpi=200)
