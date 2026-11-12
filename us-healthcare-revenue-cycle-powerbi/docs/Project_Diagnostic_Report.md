# Project Diagnostic Report — U.S. Healthcare Industry Dynamics (Project 1)

Status: Phase One complete. All findings below were verified against the project files and the raw CSVs in `datasets/` unless marked *inferred* or *needs confirmation*.

## 1. Project overview

| Item | Finding |
|---|---|
| Format | PBIP (PBIR report, TMDL semantic model); a `.pbix` copy also exists |
| Report | 6 pages: Project Overview (text only), Executive Summary, Hospital Insights, Patient Analysis, Payer-Provider Analysis, Monthly Expenses Trends |
| Model | 1 fact table (83,999 rows), 8 dimensions, 1 date table, 2 helper tables, 5 auto date tables, 1 measure table with ~35 measures |
| Domain | Healthcare revenue cycle: charges, adjustments, insurance and patient payments, accounts receivable (AR), across 11 hospitals/clinics, 4 payers, 5,117 patients, 932 physicians |
| Provenance | The `notes/` folder holds training-course PDFs,. This is a **training or synthetic dataset**, not client data. The case study must be positioned as a demonstration solution, not a delivered engagement. |

## 2. Technical architecture

**Data sources.** 11 local CSVs read from a hardcoded path (a hardcoded local drive path). The report cannot refresh on any other machine. Some file names in the model differ from those in the repo (`FactTable-2.csv`, `DimPhyscian.csv`, `DimTrancstion.csv`). All tables are Import mode.

**Model.** Star schema with a snowflake (Physician → Speciality). Active relationships run on service date. The posting-date relationship is inactive and, from the measure list, never used with `USERELATIONSHIP`.

**Structural issues**

- `Physcian_Lookup → FactTable` is bi-directional with no documented need, which risks ambiguous filter paths.
- The fact table carries calculated columns (`PatientGender`, `PatientCity`, `RegionCode` via `RELATED`) that duplicate dimension attributes and add model size.
- The patient dimension has junk columns (`fn`, `Patient_ATD`, `Rounded Age`, `PatientFullName_UPPER`) and a volatile `ageofPatient` that uses `TODAY()`.
- 5 auto date/time tables are present. `Adjustment factor (%)` is a what-if table with no business meaning.
- Naming typos are baked into the model: `Physcian`, `Trancstion`, `Ethinicity`, `Speciality`.
- Most measures have no format strings, display folders or descriptions.

**Measures.** All are descriptive. Weaknesses:

- `TotalPayment` is defined three ways (a measure, a calculated column, and inline in `TotalPayMA` and `IPTP Ratio`).
- `BadDebts` hardcodes three transaction keys. Bad debt totals only $2,968 gross, 0.02% of charges, so it is immaterial.
- `Insurance_A+`, `Avg_Pay_Females_B+` and similar are one-off measures with no business meaning.
- The Executive Summary KPI "goals" (for example $201.2K for monthly revenue) are not from any target table. They appear to be arbitrary values, which produces results like "+2796%" and "-100%".
- The `Total Expenses` KPI is actually **gross charges**, not expenses.

## 3. Critical data findings (verified)

**F1. Date parsing defect corrupts every time-based visual (Critical).**
The `dimDateServicePK` and `dimDatePostPK` columns hold mixed text formats.

- 50,706 service-date rows use `dd-mm-yyyy`.
- 33,293 rows use `m/d/yyyy`. These are all rows with day ≤ 12, a classic spreadsheet export artifact.

The model's source culture is `en-IN`, so Power Query reads the slash rows as `d/m/yyyy`, swapping day and month. I replicated that logic and reproduced the original dashboard's monthly gross-charge curve exactly: Dec-19 $4.54M, then $2.01M, $1.68M, $1.27M, $0.48M, $0.21M, $0.47M, $0.38M, $0.31M, $0.18M, and an **Oct-20 spike of $1.03M**. The Oct-20 spike and the entire trend shape are artifacts.

Under the correct `m/d/yyyy` reading, every date falls inside 16-Dec-2019 to 26-Jul-2020, the same window as the unambiguous dashed dates. The swapped reading yields dates through Dec 2020 that have no dashed counterpart. Corrected monthly gross: Dec-19 $4.54M, Jan-20 $6.43M, Feb $0.78M, Mar $0.42M, Apr $0.35M, May $0.20M, Jun $0.15M, Jul $0.10M.

**Confidence:** high on the swap (the evidence is convergent). **Needs confirmation:** whether the sharp volume fall after January 2020 reflects the true data extract (for example, a cohort or sample cut-off) or a real business change. Both the original and corrected readings show a decline, so the report should not present it as a market trend without data-owner confirmation.

**F2. `#NUM!` in `Adjustment` (10 rows).** Text errors in a numeric column. The original removes them silently, which makes totals understate adjustments without any disclosure.

**F3. AR does not reconcile.** Gross charges − adjustments − payments = $2.62M, but the `AR` column sums to $3.97M. Only 22,975 of 83,999 rows satisfy AR = Gross − Adj − Payments. 11,742 AR values are negative. *Needs confirmation of the AR definition.* Until then it should be reported with that caveat, not as proven outstanding cash.

**F4. Dates.** 688 rows are posted before they were serviced. The `DimDate` table starts 15-Dec-2019 and runs to Dec 2020, so about 5 empty months follow the data.

**F5. Referential integrity is clean.** No orphan keys across the 7 foreign keys and no duplicate dimension keys. This is a genuine strength.

**F6. Totals.** Gross $12.96M, adjustments $1.35M, insurance payments $7.49M, patient payments $1.50M, total payments $8.99M (69.4% of gross).

## 4. What the report can and cannot answer today

**Can answer:** headline volumes, monthly totals (incorrectly dated), CPT unit counts by payer, patient demographics.

**Cannot answer:**

1. Net collection rate by payer, hospital or specialty.
2. Which payers or hospitals leak the most revenue.
3. Adjustment and denial exposure by reason (denials: $416K gross, $202K adjusted).
4. Whether AR is concentrated in certain payers or procedures.
5. Productivity per physician FTE.
6. Month-over-month or like-for-like performance on a valid calendar.

Payer comparison shows what the original missed. Collection yield (payments ÷ gross) is Commercial 70.6%, Medicare 69.2%, Other 66.7% and Medicaid **62.7%**. Medicaid is also the only payer where patient payments ($244K) exceed insurer payments ($213K).

## 5. Baseline scorecard (original)

| Dimension | Weight | Score | Evidence |
|---|---:|---:|---|
| Business relevance | 20% | 5 | Revenue-cycle data is valuable, but no business question is stated. "Dynamics" is generic and KPIs are mislabeled. |
| Analytical depth | 20% | 4 | Totals, counts and a few rolling windows. No variance, mix, leakage or segmentation. Time series is corrupted by F1. |
| Data model and architecture | 15% | 4 | Sound star core and clean keys, offset by hardcoded paths, junk columns, ambiguous bi-directional join, duplicated logic, no date typing control. |
| Visual design and UX | 15% | 4 | Pastel rainbow KPI cards, shadows, two canvas sizes (1800×1100 and 1280×720), a text-only overview page, no consistent grid or navigation model. |
| Decision support | 15% | 3 | Fabricated goals, no exceptions, no ranking, no drill path to action. |
| Performance, reliability, maintainability | 10% | 3 | Cannot refresh off the author's machine, silent error removal, no documentation. |
| Executive storytelling | 5% | 4 | A title and an "Executive Summary" page, but no narrative from insight to action. |
| **Weighted baseline** | | **4.0 / 10** | |

## 6. Risks

- Executives would make decisions from a misdated trend (F1).
- KPI "goals" could be read as real targets.
- AR figures are unverified (F3).
- Any publication of this dataset as real healthcare performance would be misleading. It is training data.
- No row-level security exists, and patient names and emails sit in the model. For any real deployment, PHI handling is required.

## 7. Improvement opportunities

See `03_Transformation_Blueprint/Transformation_Blueprint.md`.
