# U.S. Healthcare Revenue Cycle Intelligence (Power BI)

Where does a provider network lose revenue between billing and cash, and which lever matters most?

This project rebuilds a healthcare billing report into a revenue-cycle model. The data is a **training dataset** (11 sites, 4 payer groups, 83,999 billing lines, Dec 2019 to Jul 2020). Findings describe this dataset only and are not real-world results.

## Key findings

| Finding | Evidence |
|---|---|
| The original report misdated 40% of lines | 33,293 of 83,999 lines had day and month swapped, understating Jan 2020 charges by $4.42M and creating a false $1.03M Oct 2020 spike (checked against the original model and an independent Python recomputation) |
| 69.4% of charges became cash | $12.96M gross, $1.35M adjustments, $8.99M collected, $2.62M derived open balance |
| The payer is the lever, not the site | Medicaid yield 62.7% vs Commercial 70.6%; the eight larger sites sit within 68.6% to 71.4% |
| Denials are concentrated in Medicare | $286K of $416K denied charges; 49% of denied value written off |
| Hospital services hold the open balance | $1.43M (54%) of the derived open balance |
| Illustrative scenario | Closing half of each payer's gap to the best payer adds about $81K (about 0.6 yield points); full closure about $162K. Sizing, not a forecast |

## Dashboard pages

| Page | Preview |
|---|---|
| Executive Overview | ![Executive Overview](images/01_executive_overview.png) |
| Payer Performance | ![Payer Performance](images/02_payer_performance.png) |
| Sites and Providers | ![Sites and Providers](images/03_sites_providers.png) |
| Leakage and Risk | ![Leakage and Risk](images/04_leakage_risk.png) |
| Scenario | ![Scenario](images/05_scenario.png) |
| Data Quality | ![Data Quality](images/06_data_quality.png) |

Supporting analysis charts: [date fix](images/01_date_fix_before_after.png), [revenue waterfall](images/02_revenue_waterfall.png), [payer yield and denials](images/03_payer_yield_and_denials.png), [scenario](images/04_scenario_gap_closure.png).

## Repository layout

```
code/      Python scripts that rebuild the summary tables and charts
data/      Aggregated summary tables (no row-level or patient data)
docs/      Case study (PDF, Word), diagnostic, change log and validation, measure inventory, data dictionary
images/    Dashboard screenshots and analysis charts
outputs/   expected_values.json (independent reference values used to validate the DAX)
powerbi/   DAX measures, theme file, model and report blueprint
```

## What changed from the original

Single `DataFolder` parameter instead of hardcoded paths, explicit date parsing, no silent row loss (10 rows kept and flagged), single-direction star schema, direct patient identifiers removed, 63 documented measures, and a six-page report on one grid with a custom theme. Full list: [Change log and validation](docs/Change_Log_and_Validation.md).

## Validation

Measures were queried live in Power BI Desktop and matched independently computed values (`outputs/expected_values.json`). No performance benchmark was run.

## Open items

- Billing volume falls 86% from January to February 2020; the cause is unconfirmed.
- Source AR reconciles to charges less adjustments and payments on only 27% of rows, so the open balance is derived.

## Documentation

- [Case study (PDF)](docs/US_Healthcare_Revenue_Cycle_Case_Study.pdf)
- [Project diagnostic](docs/Project_Diagnostic_Report.md)
- [Change log and validation](docs/Change_Log_and_Validation.md)
- [Measure inventory](docs/Measure_Inventory.md) and [DAX measures](powerbi/DAX_measures.md)
- [Data dictionary](docs/Data_Dictionary.md)

## Reproducing

The raw training files are not redistributed. With your own copy of the source CSVs:

```
pip install pandas numpy matplotlib
python code/01_build_summary_tables.py <folder-with-raw-csvs>
python code/02_make_charts.py
```

## Tools

Power BI Desktop (PBIP, TMDL semantic model), DAX, Power Query M, Python (pandas, matplotlib).

## Author

Gospel Iyioku, PhD

## Licence

All rights reserved. See [LICENSE](LICENSE).
