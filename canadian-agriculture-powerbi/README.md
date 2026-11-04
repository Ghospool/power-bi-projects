# Can Canadian Farms Afford the Technology Revolution?

**Crop mix, regional divides and the economics of precision-agriculture adoption in Canada**

A Power BI dashboard (6 pages), an R regression analysis and a written report, built on public Statistics Canada data.

> **Report:** [docs/Technical_Report.pdf](docs/Technical_Report.pdf)

## The question

The common assumption is that large, well-capitalised farms adopt precision agriculture and that farm economics is the main barrier. This project tests that against the 2021 Census of Agriculture at census-division level (n = 198), rather than the 10-province comparisons usually quoted.

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | Farm size explains little of the variation in adoption | r = 0.20 across 7 province groups |
| 2 | Crop mix explains most of it: grain/oilseed share vs. adoption | r = 0.81 (n = 198); baseline R² = 0.66 |
| 3 | The relationship holds *within* provinces | Grain-share coefficient 0.254 → 0.302 with province fixed effects; R² = 0.78 |
| 4 | British Columbia has an adoption gap that crop mix does not explain | BC effect −3.14 pts, p = 0.014 once horticulture is controlled for |
| 5 | Whether adoption pays off depends on the test | 2021 only (n = 10): p = 0.46. 2011–2023 panel with year FE (n = 130): coefficient 0.47, p = 0.005 |

The report states the limits plainly: adoption is measured once (2021), the panel cannot carry province fixed effects, and the adoption measure (GIS mapping + variable-rate application) is a proxy for precision agriculture, not AI adoption.

## Dashboard

Six pages, one story: crop mix, not farm size, explains precision-ag adoption.

### 1. Overview
![Overview](images/page1-overview.png)
Headline KPIs (15.1% adoption, r = 0.81, 198 census divisions, 181,636 farms) and adoption by province, with the key takeaways alongside.

### 2. Crop mix vs farm size
![Crop mix vs farm size](images/page2-crop-mix-vs-farm-size.png)
Each dot is a census division: grain share explains 66% of the variation in adoption. Large-farm share shows no consistent pattern (r = 0.20).

### 3. Technology and farm mix
![Technology and farm mix](images/page3-technology-farm-mix.png)
Technology use rates by province (suppressed values left blank) and what each province grows.

### 4. British Columbia anomaly
![BC anomaly](images/page4-bc-anomaly.png)
Actual adoption minus what the baseline crop-mix model predicts. With horticulture controlled for, BC's residual is -3.14 points (p = 0.014).

### 5. Does adoption pay?
![Profitability](images/page5-profitability.png)
The single-year test finds no effect (p = 0.46); the 13-year panel with year fixed effects finds +0.47 (p = 0.005).

### 6. Model results
![Model results](images/page6-model-results.png)
All regression coefficients, with caveats.

R output used in the analysis:

![R output](images/precision_ag_by_province.png)

## Repository layout

```
data/      Cleaned star-schema tables used by the Power BI model (+ regression results)
docs/      Technical report (PDF), methodology, data dictionary, dashboard guide
powerbi/   Report theme (JSON) and page-layout blueprint (HTML)
r/         Reproducible regression script and its outputs
images/    Screenshots and charts
```

## Reproduce the regression

```bash
Rscript r/precision_ag_regression.R   # run from repo root; needs R with dplyr, broom, car, ggplot2
```

Outputs: `r/outputs/*.csv` and `images/precision_ag_by_province.png`.

## Documentation

- [Methodology](docs/Methodology.md): sample, variable definitions, models, caveats
- [Data dictionary](docs/Data_Dictionary.md): every table and field in the Power BI model
- [Dashboard guide](docs/Dashboard_Guide.md): pages, visuals, model design
- [Build process](docs/Build_Process.md): the steps from raw data to dashboard
- [Technical report](docs/Technical_Report.pdf): full write-up

## Data sources

Statistics Canada tables 32-10-0379-01 (technologies used), 32-10-0231-01 (farms by type), 32-10-0103-01 (financial structure by revenue class) and 32-10-0052-01 (net farm income), used under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/reference/licence).

## Tools

Power BI (star-schema model, custom theme), R (OLS, fixed effects, VIF), Excel (research workbook), Statistics Canada open data.

## Author

Gospel Ayodele Iyioku, PhD: agricultural economist and data strategist. © 2026, all rights reserved; see [LICENSE](LICENSE). The `.pbix` is deliberately not published.
