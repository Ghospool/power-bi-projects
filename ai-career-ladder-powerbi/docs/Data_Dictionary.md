# Data dictionary (`data/`)

All tables are aggregated to occupation, tier or year. No individual-level microdata is included.

| Table | Grain | Rows | Fields |
|---|---|---|---|
| `DimOccupation` | occupation | 183 | OccupationKey, Occupation, JobZone, MajorGroup, JobZoneBand |
| `FactOccupation` | occupation | 183 | OccupationKey, BaselineWeight, EntryShareBaseline (2015-19), EntryShareRecent (2023-25), EntryShareChangePts, ObservedExposure, AutomationShare, LearningShare, AIUsageSharePct, ExposureTier(+Order), AutomationTier(+Order), SampleEntryBaseline, SampleEntryRecent |
| `FactOccupationYear` | occupation × year | 2,196 | Year, OccupationKey, EntryEmployment, ExperiencedEmployment, EntryShare |
| `FactTierYear` | exposure tier × year | 36 | Year, ExposureTier(+Order), EntryShare, IndexVsBaseline (2015-19 = 100) |
| `FactMovers` | occupation | 9 | Occupation, ChangePts, Direction, Order |
| `RegressionResults` | specification × variable | 26 | Specification, Variable, CoefPtsPerSD, SEPts, TStat, Occupations, Clusters, SpecOrder, CILow, CIHigh |
| `BootstrapResults` | variable | 2 | variable, coef_per_sd, cluster_se, t, wild_bootstrap_p, clusters, n_occ |
| `analysis_table` | Census 2010 occupation | 189 | Merged analysis table (weighted employment counts, shares, AI-usage measures); 183 occupations enter the regressions after sample filters |
| `occupation_table` | O*NET occupation | 718 | AI-usage measures joined to O*NET job zones |

`BaselineWeight` is the cumulative survey weight for 2015-19, used only for weighting, not as a headcount. In `RegressionResults`, `CoefPtsPerSD` is the effect on entry share, in percentage points, of a one standard deviation rise in the variable.
