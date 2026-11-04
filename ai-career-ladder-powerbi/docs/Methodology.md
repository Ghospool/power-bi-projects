# Methodology

## Data
| Source | Use |
|---|---|
| IPUMS CPS monthly, 2015 to Aug 2026, ages 18-40 | Employment by occupation and age |
| Anthropic Economic Index (CC BY 4.0) | AI usage by occupation: exposure, automation vs collaboration |
| O*NET 31.0 (CC BY 4.0) | Job zone (experience required) |
| Census 2010 occupation crosswalk | Links CPS occupation codes to SOC |

## Measures
- **Entry share** = employed ages 22-25 divided by employed ages 22-40, by occupation.
- **Change** = entry share in 2023-25 minus 2015-19, in percentage points.
- **Exposure** = share of an occupation's tasks that AI performs (observed usage).
- **Automation share** = delegated use divided by delegated plus collaborative use.
- **Exposure tier** = terciles of exposure; 61 occupations in each of the 183.

## Model
Change in entry share is regressed on standardised exposure and automation share. Regressions are weighted by employment (baseline survey weights) and clustered by SOC major group (21 clusters). With few clusters, inference uses a wild cluster bootstrap (Webb weights, null imposed, 4,999 draws).

## Robustness (11 specifications)
Job-zone control, exposure only, unweighted, dropping the 5 largest occupations, winsorised outcome (5/95), entry ages 22-24 and 22-27, recent windows (2022-25, 2024-25, 2025 only). Exposure is significant at 5% in 10 of 11; widening to 22-27 gives an interval that crosses zero. A pre-period placebo and an unemployment-rate outcome are also reported. Full table: [`data/RegressionResults.csv`](../data/RegressionResults.csv).

## Limits
1. Usage data are global and come from one AI product.
2. US only. A Canadian industry-level check was too coarse to test.
3. Association, not causation: pandemic recovery, interest rates, immigration and trade also affect hiring.
4. 183 occupations in 21 clusters; the pre-trend placebo is small but not zero.
5. 2026 is January to August only.
