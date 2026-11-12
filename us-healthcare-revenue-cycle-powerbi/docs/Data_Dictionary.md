# Data dictionary (published summary tables)

All files in `/data` are aggregates. They contain no patient, provider-level or row-level records.

| Metric | Definition |
|---|---|
| gross | Billed charges before adjustments |
| adj | Total adjustments (contractual + denial + other) |
| ins / pat / pay | Insurance payments / patient payments / total payments |
| open | Derived open balance = gross - adj - pay |
| ar | Accounts receivable as supplied in the source file (does not reconcile to `open`) |
| collection_yield | pay / gross |
| net_collection_rate | pay / (gross - adj) |
| adj_rate | adj / gross |
| contractual, denial_adj, other_adj | Adjustments by reason |
| denied | Gross charges on lines whose adjustment reason is Denial |
| units, patients, providers | CPT units, distinct patients, distinct providers in the slice |

`data_quality_summary.csv` lists reconciliation checks. `scenario_gap_closure.csv` gives the value of closing the yield gap to the best payer at 100% (scale linearly for other percentages).
