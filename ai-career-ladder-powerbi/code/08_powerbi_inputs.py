"""Build Power BI input tables (aggregated only; no IPUMS microdata) in powerbi/."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent
P, O, PB = ROOT / "data/processed", ROOT / "outputs", ROOT / "powerbi"; PB.mkdir(exist_ok=True)

GROUPS = {"11": "Management", "13": "Business and financial", "15": "Computer and mathematical",
          "17": "Architecture and engineering", "19": "Life, physical and social science",
          "21": "Community and social service", "23": "Legal", "25": "Education and library",
          "27": "Arts, design and media", "29": "Healthcare practitioners", "31": "Healthcare support",
          "33": "Protective service", "35": "Food preparation and serving", "37": "Building and grounds cleaning",
          "39": "Personal care and service", "41": "Sales", "43": "Office and administrative support",
          "45": "Farming, fishing and forestry", "47": "Construction and extraction",
          "49": "Installation, maintenance and repair", "51": "Production", "53": "Transportation and material moving"}

a = pd.read_csv(P / "analysis_table.csv").replace([np.inf, -np.inf], np.nan)
a = a.dropna(subset=["observed_exposure"]).reset_index(drop=True)  # dashboard uses the 183 occupations with exposure data
x = pd.read_excel(ROOT / "data/raw/crosswalks/2010-occ-codes-with-crosswalk-from-2002-2011.xls",
                  sheet_name="2010OccCodeList", header=None).iloc[:, 1:4]
x.columns = ["t", "cen", "soc"]; x = x[x.cen.astype(str).str.match(r"^\d{4}$")]
grp = pd.DataFrame({"OCC2010": x.cen.astype(int), "soc2": x.soc.astype(str).str[:2]})
grp["major_group"] = grp.soc2.map(GROUPS).fillna("Other")

dim = a[["OCC2010", "title", "job_zone"]].merge(grp[["OCC2010", "major_group"]], on="OCC2010", how="left")
dim["title"] = dim.title.str.strip().str.capitalize()
dim["job_zone_band"] = pd.cut(dim.job_zone, [0, 2.5, 3.5, 4.5, 6], labels=["Zone 1-2", "Zone 3", "Zone 4", "Zone 5"]).astype(str)
dim.rename(columns={"OCC2010": "OccupationKey", "title": "Occupation", "major_group": "MajorGroup", "job_zone": "JobZone", "job_zone_band": "JobZoneBand"}).to_csv(PB / "DimOccupation.csv", index=False)

a["exposure_tier"] = pd.qcut(a.observed_exposure, 3, labels=["Least exposed", "Middle", "Most exposed"], duplicates="drop").astype(object).fillna("No exposure data")
a["automation_tier"] = pd.qcut(a.automation_share, 3, labels=["Mostly augmentation", "Mixed", "Mostly automation"]).astype(str)
TO = {"Least exposed": 1, "Middle": 2, "Most exposed": 3}; AO = {"Mostly augmentation": 1, "Mixed": 2, "Mostly automation": 3}
fact = pd.DataFrame({
    "OccupationKey": a.OCC2010, "BaselineWeight": (a.w_entry_b + a.w_exp_b).round(0),
    "EntryShareBaseline": a.share_b, "EntryShareRecent": a.share_r, "EntryShareChangePts": a.d_share * 100,
    "ObservedExposure": a.observed_exposure, "AutomationShare": a.automation_share,
    "LearningShare": a.collaboration_learning_pct / 100, "AIUsageSharePct": a.usage_pct,
    "ExposureTier": a.exposure_tier, "ExposureTierOrder": a.exposure_tier.map(TO), "AutomationTier": a.automation_tier, "AutomationTierOrder": a.automation_tier.map(AO),
    "SampleEntryBaseline": a.n_entry_b, "SampleEntryRecent": a.n_entry_r})
fact.to_csv(PB / "FactOccupation.csv", index=False)

# yearly entry share by occupation and by exposure tier
age = pd.read_csv(P / "cps_occ_year_age.csv"); age = age[(age.status == "emp") & (age.AGE >= 22)]
age["g"] = np.where(age.AGE <= 25, "e", "x")
yo = age.pivot_table(index=["YEAR", "OCC2010"], columns="g", values="w", aggfunc="sum", fill_value=0).reset_index()
yo = yo[yo.OCC2010.isin(a.OCC2010)].merge(a[["OCC2010", "exposure_tier"]], on="OCC2010")
yo = yo[yo.exposure_tier != "No exposure data"]
yo["EntryShare"] = yo.e / (yo.e + yo.x)
yo.rename(columns={"YEAR": "Year", "OCC2010": "OccupationKey", "e": "EntryEmployment", "x": "ExperiencedEmployment"})[
    ["Year", "OccupationKey", "EntryEmployment", "ExperiencedEmployment", "EntryShare"]].round(4).to_csv(PB / "FactOccupationYear.csv", index=False)
ty = yo.groupby(["YEAR", "exposure_tier"])[["e", "x"]].sum().reset_index()
ty["EntryShare"] = ty.e / (ty.e + ty.x)
base = ty[ty.YEAR.between(2015, 2019)].groupby("exposure_tier").EntryShare.mean().rename("base")
ty = ty.merge(base, on="exposure_tier"); ty["IndexVsBaseline"] = ty.EntryShare / ty.base * 100
ty["ExposureTierOrder"] = ty.exposure_tier.map(TO)
ty.rename(columns={"YEAR": "Year", "exposure_tier": "ExposureTier"})[["Year", "ExposureTier", "ExposureTierOrder", "EntryShare", "IndexVsBaseline"]].round(4).to_csv(PB / "FactTierYear.csv", index=False)

rob = pd.read_csv(O / "robustness_results.csv"); rob = rob[rob["var"].isin(["observed_exposure", "automation_share"])]
rob["SpecOrder"] = range(len(rob)); rob["ci_low"] = rob.coef - 1.96 * rob.se; rob["ci_high"] = rob.coef + 1.96 * rob.se
for c in ("coef", "se", "ci_low", "ci_high"): rob[c] = rob[c] * 100  # to percentage points
rob.rename(columns={"spec": "Specification", "var": "Variable", "coef": "CoefPtsPerSD", "se": "SEPts", "t": "TStat",
                    "n_occ": "Occupations", "clusters": "Clusters", "ci_low": "CILow", "ci_high": "CIHigh"}).round(4).to_csv(PB / "RegressionResults.csv", index=False)
pd.read_csv(O / "bootstrap_results.csv").round(4).to_csv(PB / "BootstrapResults.csv", index=False)
for f in sorted(PB.glob("*.csv")): print(f.name, len(pd.read_csv(f)))

# static "biggest movers" table (larger occupations: baseline weight at or above the median)
big = fact.merge(dim.rename(columns={"OCC2010": "OccupationKey", "title": "Occupation"})[["OccupationKey", "Occupation"]], on="OccupationKey")
big = big[big.BaselineWeight >= big.BaselineWeight.median()].sort_values("EntryShareChangePts")
mv = pd.concat([big.head(5), big.tail(4)])
pd.DataFrame({"Occupation": mv.Occupation.values, "ChangePts": mv.EntryShareChangePts.round(3).values,
              "Direction": np.where(mv.EntryShareChangePts.values < 0, "Decline", "Gain"), "Order": range(len(mv))}).to_csv(PB / "FactMovers.csv", index=False)
print("FactMovers", len(mv))
