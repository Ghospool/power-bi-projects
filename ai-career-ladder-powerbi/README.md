# Is AI Breaking the Career Ladder?

**Where AI does more of the work, fewer young workers are employed.** A Power BI report, Python analysis and written report testing whether AI exposure is associated with weaker entry-level employment in the US, 2015 to August 2026.

> **Report:** [docs/AI_Career_Ladder_Report.pdf](docs/AI_Career_Ladder_Report.pdf) · **Walkthrough video:** `<ADD LINK HERE>`

## The question

Most commentary counts jobs lost to AI. This project asks a different question: are *junior* roles, the first rung where expertise is built, being hired less often where AI already does a lot of the work? It also tests whether *how* AI is used (delegating vs. working alongside it) matters.

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | Entry-level share fell in the most AI-exposed occupations and rose in the least exposed | -1.06 pts (most exposed) vs +0.21 pts (least exposed); gap -1.27 pts |
| 2 | The effect is statistically distinguishable from zero | Wild-bootstrap p = 0.024; 183 occupations, 21 clusters |
| 3 | The gap opens from 2023 | 2026 index (2015-19 = 100): least exposed 98, middle 93, most exposed 91 |
| 4 | How AI is used does not matter once exposure is accounted for | Automation share: wild-bootstrap p = 0.987 |
| 5 | Robust in 10 of 11 specifications | One SD of exposure = about -0.5 to -0.6 pts; weaker when entry age widened to 22-27 (interval crosses zero) |
| 6 | Looks like fewer hires, not layoffs | No effect on unemployment rate of ages 22-25 (+0.19, CI -0.36 to +0.73) |

A pre-period placebo (2015-16 vs 2018-19) is small and not significant (-0.17, CI -0.43 to +0.09). This is an association from public data, not proof of causation.

## Dashboard pages

### 1. Headline
![Headline](images/page1-headline.png)

### 2. Trend
![Trend](images/page2-trend.png)

### 3. Explorer
![Explorer](images/page3-explorer.png)

### 4. Use pattern (the null result)
![Use pattern](images/page4-use-pattern.png)

### 5. Robustness
![Robustness](images/page5-robustness.png)

### 6. Methods and limits
![Method](images/page6-method.png)

## Repository layout

```
docs/      Report PDF, methodology, data dictionary
images/    Dashboard page images
data/      Aggregated tables behind the Power BI model (no microdata)
code/      Python pipeline, 00 to 08
outputs/   Charts and result tables
powerbi/   DAX measures, theme, dashboard blueprint
```

## Documentation

- [Methodology](docs/Methodology.md)
- [Data dictionary](docs/Data_Dictionary.md)
- [Report (PDF)](docs/AI_Career_Ladder_Report.pdf)
- [Dashboard blueprint](powerbi/Dashboard_Blueprint.md) and [DAX measures](powerbi/Measures.dax)

## Reproducing

Scripts `code/00` to `code/08` rebuild the occupation table, entry-level outcomes, robustness checks, bootstrap, charts and Power BI input tables from raw downloads. Raw IPUMS CPS microdata is **not** redistributed: register at [ipums.org](https://cps.ipums.org), download the extract, and place it under `data/raw/`. The dashboard-building scripts are not published.

## Data and attribution

IPUMS CPS monthly, 2015 to August 2026, ages 18-40 (Flood et al.). Anthropic Economic Index (CC BY 4.0). O*NET 31.0 (CC BY 4.0). US Census 2010 occupation crosswalk. Statistics Canada tables 14-10-0023-01 and 33-10-1167-01 for the Canadian check.

## Tools

Power BI (DAX), Python (pandas, numpy, matplotlib), weighted regression with wild cluster bootstrap.

## Author

Gospel Iyioku, PhD. © 2026, all rights reserved; see [LICENSE](LICENSE). The `.pbix` and Power BI project source are deliberately not published.
