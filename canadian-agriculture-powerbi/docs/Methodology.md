# Methodology

## Unit of analysis and sample
Census divisions (CDs) from the 2021 Census of Agriculture. 283 CDs have technology data; **198** have non-suppressed values for every variable used and at least 10 farms. The other 85 are excluded, mostly because of Statistics Canada confidentiality suppression in low-farm-count areas. Joins use the DGUID geographic identifier.

## Variables

| Variable | Definition |
|---|---|
| `adoption_rate` | Mean of two shares, % of farms using GIS mapping and % using variable-rate input application: `100 × (GIS + VariableRate) / (2 × TotalFarms)` |
| `grain_share` | % of farms classified as oilseed and grain (NAICS 1111) |
| `supply_share` | % of farms that are dairy (NAICS 112120) or poultry/egg (NAICS 1123) |
| `horticulture_share` | % of farms that are fruit, vegetable or greenhouse (used in the BC test) |
| `margin` | Realized net farm income ÷ total cash receipts, by province and year |

## Models (all OLS, classical standard errors)

| # | Model | N | R² |
|---|---|---|---|
| 1 | adoption ~ grain share + supply-managed share | 198 | 0.661 |
| 2 | model 1 + province fixed effects | 198 | 0.778 |
| 3 | model 2 + horticulture share (BC effect −3.14, p = 0.014) | 198 | 0.806 |
| 4 | margin ~ adoption + grain share, 2021 only | 10 | 0.746 |
| 5–6 | margin ~ grain share (± adoption), year fixed effects, 2011–2023 | 130 | 0.478 / 0.511 |

Full coefficients: [`data/RegressionResults.csv`](../data/RegressionResults.csv). Models 1–2 are reproduced by [`r/precision_ag_regression.R`](../r/precision_ag_regression.R) (R² 0.6612 and 0.7775 match).

## Checks performed
- Grain-share vs. adoption correlation recomputed from `data/FactCD.csv`: r = 0.813, n = 198.
- Baseline model coefficients recomputed independently (intercept 5.568, grain 0.254, R² 0.661).
- Supply-managed share loses significance (p = 0.76) once grain share is included; the two are correlated (r = −0.38). This is why the 7-province result (r = −0.55) should not be over-read.

## Limitations
1. Adoption and profitability sit at different geographic levels (CD vs. province); they are complementary, not one model.
2. Adoption is observed once (2021), so the panel has year but not province fixed effects. An unobserved persistent province factor cannot be ruled out.
3. The 2021 single-year profitability test has 7 degrees of freedom and a distorted commodity-price year.
4. PEI (3 CDs) and NB (8) province effects are suggestive only.
5. GIS + variable-rate is a proxy for precision agriculture, not AI adoption.
6. The BC gap is identified but not explained (terrain, parcel size and extension access are untested).
