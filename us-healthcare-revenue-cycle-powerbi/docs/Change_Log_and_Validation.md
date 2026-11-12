# Change Log and Validation Results

Original files: the original project (kept unchanged). Enhanced files: the enhanced Power BI project.
Build scripts that generated the model and report are in the build scripts so every change is reproducible.

## 1. Technical change log

| # | Area | Original | Enhanced | Why |
|---|---|---|---|---|
| 1 | Data source | 11 hardcoded local drive paths, some file names not in the repo | One `DataFolder` parameter pointing at `the project data folder` | Refreshable on any machine; one place to change |
| 2 | Dates | Mixed text dates typed as `date` under `en-IN`; 33,293 `m/d/yyyy` rows had day and month swapped | Explicit parsing of both formats (`d-M-yyyy` and `M/d/yyyy`, `en-US`) | Fixes every time-based visual (see item 2 evidence below) |
| 3 | `Adjustment` errors | 10 `#NUM!` rows removed silently (83,989 rows loaded) | Rows kept, amount set to 0, flagged in `Adjustment Error` and reported | No silent data loss; totals now reconcile to the CSV |
| 4 | Fact table | 18 columns incl. duplicate `Check Dimension`, 4 `RELATED` calculated columns, a duplicate `TotalPayment` column | 16 source columns renamed to business names plus `Posting Lag (Days)` and `Adjustment Error`; calculated columns removed; raw amounts hidden | Smaller model; one definition of each number |
| 5 | Provider / specialty | Snowflake with a bi-directional filter | Specialty merged into `Dim Provider` in Power Query; all relationships single-direction | Removes ambiguity and a slow filter path. Specialty codes `C6`/`C9` are text, which also removes the original's type-mismatch error query |
| 6 | Patient dimension | Names and emails loaded; junk columns (`fn`, `Patient_ATD`, `Rounded Age`, upper-case name); age from `TODAY()` | Direct identifiers excluded; `Age Band` added; spelling fixed (`Ethnicity`) | Privacy by design; stable output |
| 7 | Date table | `DimDate` from CSV (15 Dec 2019 to Dec 2020), 5 auto date tables | DAX calendar derived from the data (Dec 2019 to Aug 2020), marked as date table, auto date/time off | No empty future months; fewer hidden tables |
| 8 | Role-playing dates | Posting-date relationship inactive and unused | Same relationship kept inactive, now used by `Charges by Post Date` via `USERELATIONSHIP` | Posting-lag analysis |
| 9 | Helper tables | `Adjustment factor (%)` what-if, `BadDebtTable`, `Measure Table` | Removed what-if and bad-debt table (bad debt is $2,968, 0.02% of charges); added `Waterfall Step` and `Gap Closure` | Remove noise; add decision tools |
| 10 | Naming | `Physcian_Lookup`, `Trancstion_Lookup`, `Ethinicity` | `Dim Provider`, `Dim Transaction`, `Ethnicity` | Professional naming |
| 11 | Measures | ~35 descriptive measures, mostly no format strings; one-off measures (`Insurance_A+`, `Avg_Pay_Females_B+`); inline duplicates of Total Payment; hardcoded keys in `BadDebts` | 63 governed measures in 9 display folders with formats and descriptions (see `Measure_Inventory.md`) | Reuse and consistency |
| 12 | Model settings | Implicit measures allowed | `discourageImplicitMeasures` on | Forces use of governed measures |
| 13 | Report | 6 pages on two canvas sizes (1800x1100 and 1280x720), text-only overview page, pastel KPI cards, unsourced "goals" | 6 purpose-built pages on one 1280x720 grid, custom theme, consistent navigation, synced month and payer slicers | Executive readability |
| 14 | Labels | "Total Expenses" (really gross charges) | "Gross charges" | Accuracy |

### Mapping of original measures to the new model

| Original | New |
|---|---|
| TotalInsurancePay, TotalPatientPay, TotalPayment | Insurance Payments, Patient Payments, Total Payments |
| TotalGrossExpense | Gross Charges |
| %InsurancePay, IPTP Ratio, %PaymentPay | Insurance Share of Payments, Patient Share of Payments |
| ARGE Ratio | Open Balance % of Gross (derived) and Reported AR (source) |
| TotalDeficit, AverageDeficit | Open Balance (Derived) |
| BadDebts | Other Adjustments (bad debt included, immaterial) |
| QTDPayment, YTDPayment, Previous MonthPay | Total Payments PM, Total Payments MoM %, Collection Yield 3M Rolling (QTD/YTD dropped: the data covers under 8 months) |
| 10DayROllingPay, TotalPayMA | Collection Yield 3M Rolling |
| CountPatient, DistinctPatient | Active Patients |
| Gender, blood-group and tobacco one-offs | Replaced by slicing the governed measures on `Dim Patient` attributes |

## 2. Evidence for the date defect (verified in the original model)

Querying the original model running in Power BI Desktop (read-only) returned 83,989 rows and monthly gross charges of Dec-19 $4,536,021; Jan-20 $2,010,432; Feb-20 $1,683,873; Mar-20 $1,266,976; Apr-20 $483,683; Oct-20 $1,030,527; Dec-20 $104,922. These match a Python replication of "read `m/d/yyyy` as `d/m/yyyy`" to within the 10 rows the original dropped (at most $1,119 in total; for example Feb-20 differs by $936). The corrected series is Dec-19 $4,536,021; Jan-20 $6,433,088; Feb-20 $776,190; Mar-20 $416,011; Apr-20 $348,015; May-20 $195,246; Jun-20 $154,217; Jul-20 $101,070. The totals differ from the original by $1,119 (the 10 rows with `#NUM!` adjustments).

## 3. Validation status (what is and is not verified)

| Check | Status | Method / result |
|---|---|---|
| Original numbers captured | Verified | Live DAX against the original model; saved in `outputs/expected_values.json` under `original_model_reference` |
| Independent expected values for the enhanced model | Verified (Python) | `outputs/expected_values.json`: totals, payer, location, CPT group, adjustment reason, specialty, month, data-quality counts, scenario values |
| Semantic model parses | Verified | The TMDL folder imported without error into the Power BI Modeling engine (offline) |
| DAX syntax and results | **Verified in Desktop** | After refresh, 60+ measures were queried live and matched `outputs/expected_values.json` exactly: 83,999 rows; gross $12,959,859.22; payments $8,988,015.21; open balance $2,617,594.01; reported AR $3,971,844.01; yield 69.353%; contractual/denial/other adjustments $845,316/$202,100/$306,834; denied $415,952.16; 5,117 patients; 932 providers; FTE 711.74; 10 repaired rows; 688 posted-before-service; 11,742 negative AR; 22,975 reconciling rows; payer yields; monthly series (Dec-19 $4,536,021 to Jul-20 $101,070); waterfall; Pareto (Hospital 54.5% cumulative); scenario at 50% $80,956; specialty and location values |
| Report JSON well-formed | Verified | 134 visual files plus pages, report and theme parse as JSON |
| Report field references | Verified | All 113 field references resolve to existing tables, columns or measures; 6 navigation targets resolve; no visual leaves the 1280x720 canvas |
| Report renders in Desktop | **Verified** | All six pages opened and were reviewed from Desktop screenshots after the fixes in section 5 |
| Data refresh from CSV | **Verified** | Refresh in Desktop loaded all 11 files from the `DataFolder` parameter |
| Performance before and after | Not measured | No benchmark was run; model size and query timing are untested |
| Slicer and cross-filter behaviour | Not yet verified | Needs Desktop |

### Expected key results to confirm after refresh (from `outputs/expected_values.json`)

| Measure | Expected |
|---|---|
| Fact rows | 83,999 |
| Gross Charges | $12,959,859.22 |
| Total Adjustments | $1,354,250 |
| Insurance Payments / Patient Payments | $7,490,680 / $1,497,335.21 |
| Total Payments | $8,988,015.21 |
| Collection Yield | 69.35% |
| Net Collection Rate | 77.45% |
| Open Balance (Derived) | $2,617,594.01 |
| Reported AR | $3,971,844.01 |
| Contractual / Denial / Other adjustments | $845,316 / $202,100 / $306,834 |
| Denied Charges | $415,952.16 |
| Active Patients / Providers | 5,117 / 932 |
| Active FTE | 711.74 |
| Medicaid / Commercial / Medicare / Other yield | 62.65% / 70.60% / 69.15% / 66.67% |
| Adjustment Errors Repaired | 10 |
| Lines posted before service | 688 |
| Negative AR lines | 11,742 |
| AR rows reconciling | 22,975 (27.4%) |
| Scenario at 100% closure | $161,912 (50%: $80,956) |

## 4. Known limitations and outstanding risks

1. DAX is verified; page layouts still need visual sign-off in Desktop (see defects log below).
2. The volume collapse after Jan 2020 is unexplained. Month-over-month measures after January compare very different volumes.
3. AR definition unconfirmed; open balance is derived.
4. Visual formatting properties were written without a schema validator; if Desktop rejects any property it will say so on open, and it will be fixed there.
5. No row-level security. The model has no direct patient identifiers, but real deployment would still need access governance.
6. The dataset is a training dataset; no real-world outcomes are claimed.

## 5. Defects found on first open in Desktop

| # | Defect | Fix |
|---|---|---|
| 1 | Desktop refused to open the file: `Unsupported Table name "Measures"` (reserved name). The offline TMDL import had not caught it. | Table renamed `Key Measures`; helper table `Gap Closure %` also renamed `Gap Closure` as a precaution. Model and report regenerated; field references re-checked (113 resolve). |
| 2 | Desktop rejected 10 slicers: `syncGroup` was written at the root of `visual.json`. | Moved inside the `visual` object. Desktop's own validator reported only this issue, so the rest of the report definition passed its schema checks. |
| 3 | First render (before data refresh): navigation buttons showed no labels or styling; header title invisible (white text on the textbox's default white background); footer and takeaway heading text clipped. | Button text, fill and outline now carry the `default` state selector; text boxes have a transparent background with no border; text box heights increased. Needs re-check after reopening. |
| 4 | "Some of the tables have incomplete or no data", `(Blank)` cards and "Error fetching data" on two visuals. | Expected on first open: the model has no cached data and the calculated date table (`DimDate`) is not populated until a refresh. To be re-checked after Refresh. |
| 5 | DAX review after refresh: takeaway text printed `$8,988,015.2M` (the `,,` scaling does not work with decimals in `FORMAT`). | Values divided by 1,000,000 before formatting; takeaways now read `$8.99M`. |
| 6 | Analytical review: Genesis Hospital Center ($1.9K of charges) was flagged "Above network" on noise. | `Yield Status` now returns "Low volume" for entities under 1% of network charges; colour measure updated. |
| 7 | Review of first live screenshots (data loaded, numbers correct): navigation labels not rendering (action-button text property ignored); slicers repeated the field name as a second header; stray scrollbars on small text boxes; waterfall in default red/green with truncated axis labels; location scorecard expanded into a tree (two row fields) and cut off its last column; counters rounded to "84K" and "(Blank)"; truncated caveat card; scenario slicer showed "All" while the measure used 50%. | Labels are now text boxes under transparent navigation buttons; slicer headers off; text boxes enlarged; waterfall uses navy/red/amber with shorter step names (model change applied live, then saved); location scorecard single row field and sorted by size; counters show exact values with `+0` on the blank one; caveat is a static text box; new `Scenario Setting` measure shows the closure percentage in use; Status columns are coloured by `Yield Status Color`; theme palette reordered so multi-series charts use teal, amber, grey, navy. |
