"""Build occupation-level table: AI usage (Anthropic Economic Index) x O*NET job zone.
Inputs: data/raw/anthropic_economic_index, data/raw/onet/db_31_0_csv
Output: data/processed/occupation_table.csv
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
AEI = ROOT / "data/raw/anthropic_economic_index/release_2026_06_26/data/aei_claude_ai_2026-06-26.csv"
ONET = ROOT / "data/raw/onet/db_31_0_csv"
OUT = ROOT / "data/processed"; OUT.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(AEI)
s = d[(d.category_name == "soc_occupation") & (d.geo_id == "GLOBAL") & (d.hierarchy_level == 0)]
keep = ["pct", "collaboration_bucket_automation_pct", "collaboration_bucket_augmentation_pct",
        "collaboration_learning_pct", "collaboration_validation_pct", "human_education_years_mean",
        "ai_autonomy_mean", "use_case_work_pct", "human_only_time_mean"]
s = s[s.metric_id.isin(keep)]
w = s.pivot_table(index=["node_external_id", "node_name"], columns="metric_id", values="value", aggfunc="mean").reset_index()
w = w.rename(columns={"node_external_id": "onet_soc", "node_name": "title"})
w["soc6"] = w.onet_soc.str[:7]

w["automation_share"] = w.collaboration_bucket_automation_pct / (
    w.collaboration_bucket_automation_pct + w.collaboration_bucket_augmentation_pct)

jz = pd.read_csv(ONET / "job_zones.csv").rename(columns={"O*NET-SOC Code": "onet_soc", "Job Zone": "job_zone"})
w = w.merge(jz[["onet_soc", "job_zone"]], on="onet_soc", how="left")

exp = pd.read_csv(ROOT / "data/raw/anthropic_economic_index/labor_market_impacts/job_exposure.csv").rename(columns={"occ_code": "soc6"})
w = w.merge(exp[["soc6", "observed_exposure"]].drop_duplicates("soc6"), on="soc6", how="left")

w.to_csv(OUT / "occupation_table.csv", index=False)
print(len(w), "occupations;", w.job_zone.notna().sum(), "with job zone;", w.observed_exposure.notna().sum(), "with exposure")
