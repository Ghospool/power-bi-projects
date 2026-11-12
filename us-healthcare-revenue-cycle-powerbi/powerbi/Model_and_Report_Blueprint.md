# Model and report blueprint

## Semantic model (star schema, import mode, all relationships single-direction)

| Table | Role | Notes |
|---|---|---|
| Fact Billing | Fact (83,999 lines) | Gross charge, adjustment, insurance and patient payment, source AR, posting lag, adjustment-error flag |
| DimDate | Date table (DAX) | Derived from the data window; marked as date table; auto date/time off. Service date is the active relationship; posting date is inactive and used through `USERELATIONSHIP` |
| Dim Payer, Dim Location, Dim Provider, Dim Patient, Dim CPT, Dim Diagnosis, Dim Transaction | Dimensions | Specialty merged into Dim Provider; no direct patient identifiers |
| Waterfall Step, Gap Closure | Helper tables | Drive the leakage waterfall and the scenario slicer |
| Key Measures | Measure table | 63 measures in 9 display folders (see `DAX_measures.md`) |

Source parameter: one `DataFolder` parameter replaces all hardcoded paths. Dates are parsed explicitly (`d-M-yyyy` and `M/d/yyyy`, en-US); rows with an unreadable adjustment are kept with the amount set to 0 and flagged.

## Report (six pages, 1280 x 720, custom theme `RCM_Executive_Theme.json`)

1. Executive Overview: gross to cash KPIs, leakage waterfall, monthly trend, three generated takeaways.
2. Payer Performance: yield and mix by payer, gap to best payer, status flags.
3. Sites and Providers: location scorecard, specialty productivity per FTE.
4. Leakage and Risk: adjustment reasons, denials, Pareto of open balance by CPT group.
5. Scenario: closing a chosen share of each payer's yield gap to the best payer. Sizing only, not a forecast.
6. Data Quality: row counts, date repair, flagged rows, AR reconciliation, caveats.
