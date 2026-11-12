# DAX measures (table `Key Measures`)

Full expressions exported from the semantic model. 63 measures in display folders. Formats and folders are listed with each measure.


## 1. Core Financials

### Gross Charges

Total billed charges before adjustments (the original report labelled this 'Total Expenses').

```dax
Gross Charges =
SUM('Fact Billing'[Gross Charge])
```

Format: `$#,0`

### Total Adjustments

Dollars removed from charges that will not be collected (contractual, denial, write-off, other).

```dax
Total Adjustments =
SUM('Fact Billing'[Adjustment])
```

Format: `$#,0`

### Insurance Payments

```dax
Insurance Payments =
SUM('Fact Billing'[Insurance Payment])
```

Format: `$#,0`

### Patient Payments

```dax
Patient Payments =
SUM('Fact Billing'[Patient Payment])
```

Format: `$#,0`

### Total Payments

Cash collected from payers and patients.

```dax
Total Payments =
[Insurance Payments] + [Patient Payments]
```

Format: `$#,0`

### Open Balance (Derived)

Gross charges less adjustments less payments. Reconcilable by construction; preferred over source AR until its definition is confirmed.

```dax
Open Balance (Derived) =
[Gross Charges] - [Total Adjustments] - [Total Payments]
```

Format: `$#,0`

### Reported AR

Accounts receivable exactly as supplied in the source file. Does not reconcile to the derived open balance.

```dax
Reported AR =
SUM('Fact Billing'[AR])
```

Format: `$#,0`

### Reported AR vs Derived Variance

```dax
Reported AR vs Derived Variance =
[Reported AR] - [Open Balance (Derived)]
```

Format: `$#,0`


## 2. Performance Ratios

### Collection Yield

Total payments divided by gross charges.

```dax
Collection Yield =
DIVIDE([Total Payments], [Gross Charges])
```

Format: `0.0%`

### Net Collection Rate

Total payments divided by collectible charges (gross less adjustments).

```dax
Net Collection Rate =
DIVIDE([Total Payments], [Gross Charges] - [Total Adjustments])
```

Format: `0.0%`

### Adjustment Rate

```dax
Adjustment Rate =
DIVIDE([Total Adjustments], [Gross Charges])
```

Format: `0.0%`

### Open Balance % of Gross

```dax
Open Balance % of Gross =
DIVIDE([Open Balance (Derived)], [Gross Charges])
```

Format: `0.0%`

### Patient Share of Payments

```dax
Patient Share of Payments =
DIVIDE([Patient Payments], [Total Payments])
```

Format: `0.0%`

### Insurance Share of Payments

```dax
Insurance Share of Payments =
DIVIDE([Insurance Payments], [Total Payments])
```

Format: `0.0%`


## 3. Leakage & Denials

### Contractual Adjustments

Expected, contract-driven write-downs.

```dax
Contractual Adjustments =
CALCULATE([Total Adjustments], 'Dim Transaction'[Adjustment Reason] = "Contractual")
```

Format: `$#,0`

### Denial Adjustments

```dax
Denial Adjustments =
CALCULATE([Total Adjustments], 'Dim Transaction'[Adjustment Reason] = "Denial")
```

Format: `$#,0`

### Other Adjustments

All adjustments that are neither contractual nor denial, including adjustments recorded on bill, invoice and payment lines.

```dax
Other Adjustments =
[Total Adjustments] - [Contractual Adjustments] - [Denial Adjustments]
```

Format: `$#,0`

### Denied Charges

```dax
Denied Charges =
CALCULATE([Gross Charges], 'Dim Transaction'[Adjustment Reason] = "Denial")
```

Format: `$#,0`

### Denied Charges % of Gross

```dax
Denied Charges % of Gross =
DIVIDE([Denied Charges], [Gross Charges])
```

Format: `0.0%`

### Denial Write-off Rate

Share of denied charges that were written off.

```dax
Denial Write-off Rate =
DIVIDE([Denial Adjustments], [Denied Charges])
```

Format: `0.0%`

### Controllable Leakage

Adjustments other than contractual; the pool management can influence.

```dax
Controllable Leakage =
[Denial Adjustments] + [Other Adjustments]
```

Format: `$#,0`

### Controllable Leakage % of Gross

```dax
Controllable Leakage % of Gross =
DIVIDE([Controllable Leakage], [Gross Charges])
```

Format: `0.0%`

### Waterfall Value

Signed value per waterfall step. The chart's automatic total equals the derived open balance.

```dax
Waterfall Value =
SWITCH(
    SELECTEDVALUE('Waterfall Step'[Order]),
    1, [Gross Charges],
    2, -[Contractual Adjustments],
    3, -[Denial Adjustments],
    4, -[Other Adjustments],
    5, -[Insurance Payments],
    6, -[Patient Payments]
)
```

Format: `$#,0`

### Cumulative Open Balance % (CPT Group)

Pareto line: cumulative share of open balance, CPT groups ranked descending.

```dax
Cumulative Open Balance % (CPT Group) =
VAR _cur = [Open Balance (Derived)]
VAR _t = ALLSELECTED('Dim CPT'[CPT Group])
RETURN DIVIDE(
    SUMX(FILTER(_t, [Open Balance (Derived)] >= _cur), [Open Balance (Derived)]),
    SUMX(_t, [Open Balance (Derived)])
)
```

Format: `0%`


## 4. Volume & Productivity

### Procedure Units

```dax
Procedure Units =
SUM('Fact Billing'[CPT Units])
```

Format: `#,0`

### Billing Lines

```dax
Billing Lines =
COUNTROWS('Fact Billing')
```

Format: `#,0`

### Active Patients

```dax
Active Patients =
DISTINCTCOUNT('Fact Billing'[Patient Key])
```

Format: `#,0`

### Active Providers

```dax
Active Providers =
DISTINCTCOUNT('Fact Billing'[Provider Key])
```

Format: `#,0`

### Active FTE

Sum of FTE for providers with billing activity in the current filter context.

```dax
Active FTE =
SUMX(
    VALUES('Dim Provider'[Provider Key]),
    IF(CALCULATE(COUNTROWS('Fact Billing')) > 0, CALCULATE(MAX('Dim Provider'[FTE])))
)
```

Format: `#,0.0`

### Payments per Active FTE

```dax
Payments per Active FTE =
DIVIDE([Total Payments], [Active FTE])
```

Format: `$#,0`

### Gross Charge per Unit

```dax
Gross Charge per Unit =
DIVIDE([Gross Charges], [Procedure Units])
```

Format: `$#,0.00`

### Payments per Patient

```dax
Payments per Patient =
DIVIDE([Total Payments], [Active Patients])
```

Format: `$#,0`


## 5. Time Intelligence

### Gross Charges PM

```dax
Gross Charges PM =
CALCULATE([Gross Charges], PREVIOUSMONTH(DimDate[Date]))
```

Format: `$#,0`

### Gross Charges MoM %

```dax
Gross Charges MoM % =
DIVIDE([Gross Charges] - [Gross Charges PM], [Gross Charges PM])
```

Format: `+0.0%;-0.0%;0.0%`

### Total Payments PM

```dax
Total Payments PM =
CALCULATE([Total Payments], PREVIOUSMONTH(DimDate[Date]))
```

Format: `$#,0`

### Total Payments MoM %

```dax
Total Payments MoM % =
DIVIDE([Total Payments] - [Total Payments PM], [Total Payments PM])
```

Format: `+0.0%;-0.0%;0.0%`

### Collection Yield PM

```dax
Collection Yield PM =
CALCULATE([Collection Yield], PREVIOUSMONTH(DimDate[Date]))
```

Format: `0.0%`

### Collection Yield MoM (pts)

Percentage-point change in yield versus prior month.

```dax
Collection Yield MoM (pts) =
[Collection Yield] - [Collection Yield PM]
```

Format: `+0.0%;-0.0%;0.0%`

### Collection Yield 3M Rolling

```dax
Collection Yield 3M Rolling =
VAR _p = DATESINPERIOD(DimDate[Date], MAX(DimDate[Date]), -3, MONTH)
RETURN DIVIDE(CALCULATE([Total Payments], _p), CALCULATE([Gross Charges], _p))
```

Format: `0.0%`

### Charges by Post Date

Gross charges attributed to the date they were posted rather than serviced.

```dax
Charges by Post Date =
CALCULATE([Gross Charges], USERELATIONSHIP('Fact Billing'[Post Date], DimDate[Date]))
```

Format: `$#,0`

### Average Posting Lag (Days)

```dax
Average Posting Lag (Days) =
AVERAGE('Fact Billing'[Posting Lag (Days)])
```

Format: `0.0`

### Lines Posted Before Service

```dax
Lines Posted Before Service =
CALCULATE(COUNTROWS('Fact Billing'), 'Fact Billing'[Posting Lag (Days)] < 0)
```

Format: `#,0`


## 6. Benchmarking & Scenario

### Network Yield

Collection yield for the whole network under the current date and patient filters; the benchmark for payer, site, provider and service comparisons.

```dax
Network Yield =
CALCULATE(
    [Collection Yield],
    REMOVEFILTERS('Dim Payer'), REMOVEFILTERS('Dim Location'), REMOVEFILTERS('Dim Provider'), REMOVEFILTERS('Dim CPT')
)
```

Format: `0.0%`

### Yield Gap vs Network (pts)

```dax
Yield Gap vs Network (pts) =
[Collection Yield] - [Network Yield]
```

Format: `+0.0%;-0.0%;0.0%`

### Best Payer Yield

Highest collection yield among payers; the scenario benchmark.

```dax
Best Payer Yield =
MAXX(ALL('Dim Payer'[Payer]), [Collection Yield])
```

Format: `0.0%`

### Scenario Additional Collections

ILLUSTRATIVE: extra collections if each payer closed the selected share of its yield gap to the best payer. Not a forecast. Part of the gap is contract-driven and not recoverable.

```dax
Scenario Additional Collections =
VAR _bench = [Best Payer Yield]
RETURN [Gap Closure % Value] * SUMX(
    VALUES('Dim Payer'[Payer]),
    [Gross Charges] * MAX(0, _bench - [Collection Yield])
)
```

Format: `$#,0`

### Scenario Yield

```dax
Scenario Yield =
DIVIDE([Total Payments] + [Scenario Additional Collections], [Gross Charges])
```

Format: `0.0%`

### Scenario Uplift (pts)

```dax
Scenario Uplift (pts) =
[Scenario Yield] - [Collection Yield]
```

Format: `+0.0%;-0.0%;0.0%`

### Scenario Setting

Shows which gap-closure percentage the scenario is using.

```dax
Scenario Setting =
"Gap closure applied: " & FORMAT([Gap Closure % Value], "0%") & IF(HASONEVALUE('Gap Closure'[Gap Closure %]), "", " (default; pick a value in the slicer)")
```


## 7. Exception Flags

### Yield Status

Flags entities more than 3 percentage points from the network yield. Entities with under 1% of network charges are shown as Low volume.

```dax
Yield Status =
VAR _network = CALCULATE([Gross Charges], REMOVEFILTERS('Dim Payer'), REMOVEFILTERS('Dim Location'), REMOVEFILTERS('Dim Provider'), REMOVEFILTERS('Dim CPT'))
RETURN IF(
    ISBLANK([Gross Charges]), BLANK(),
    IF([Gross Charges] < 0.01 * _network, "Low volume",
    IF([Yield Gap vs Network (pts)] < -0.03, "Below network",
    IF([Yield Gap vs Network (pts)] > 0.03, "Above network", "In line")))
)
```

### Yield Status Color

Hex colour for conditional formatting.

```dax
Yield Status Color =
SWITCH([Yield Status], "Below network", "#C8453D", "Above network", "#2E9E6B", "#5B6B7F")
```


## 8. Data Quality

### Fact Rows

```dax
Fact Rows =
COUNTROWS('Fact Billing')
```

Format: `#,0`

### Adjustment Errors Repaired

Rows whose Adjustment value was '#NUM!' in the source; set to 0 and kept (original model dropped them silently).

```dax
Adjustment Errors Repaired =
CALCULATE(COUNTROWS('Fact Billing'), 'Fact Billing'[Adjustment Error] = TRUE())
```

Format: `#,0`

### Rows Without Service Date

```dax
Rows Without Service Date =
CALCULATE(COUNTROWS('Fact Billing'), ISBLANK('Fact Billing'[Service Date])) + 0
```

Format: `#,0`

### AR Rows Reconciling

```dax
AR Rows Reconciling =
SUMX(
    'Fact Billing',
    IF(ABS('Fact Billing'[AR] - ('Fact Billing'[Gross Charge] - 'Fact Billing'[Adjustment] - 'Fact Billing'[Insurance Payment] - 'Fact Billing'[Patient Payment])) < 0.01, 1, 0)
)
```

Format: `#,0`

### AR Rows Reconciling %

```dax
AR Rows Reconciling % =
DIVIDE([AR Rows Reconciling], [Fact Rows])
```

Format: `0.0%`

### Negative AR Lines

```dax
Negative AR Lines =
CALCULATE(COUNTROWS('Fact Billing'), 'Fact Billing'[AR] < 0)
```

Format: `#,0`

### Service Window

```dax
Service Window =
FORMAT(CALCULATE(MIN('Fact Billing'[Service Date]), ALL(DimDate)), "d mmm yyyy") & " to " & FORMAT(CALCULATE(MAX('Fact Billing'[Service Date]), ALL(DimDate)), "d mmm yyyy")
```


## 9. Narrative

### Insight: Collections

```dax
Insight: Collections =
IF(ISBLANK([Gross Charges]), "No data in selection.",
"Collected " & FORMAT([Total Payments] / 1000000, "$#,0.00") & "M of " & FORMAT([Gross Charges] / 1000000, "$#,0.00") & "M charged (" & FORMAT([Collection Yield], "0.0%") & "). Adjustments removed " & FORMAT([Adjustment Rate], "0.0%") & " of charges; " & FORMAT([Open Balance % of Gross], "0.0%") & " remains open.")
```

### Insight: Weakest Payer

```dax
Insight: Weakest Payer =
VAR _total = [Gross Charges]
VAR _t = FILTER(ADDCOLUMNS(ALLSELECTED('Dim Payer'[Payer]), "@y", [Collection Yield], "@g", [Gross Charges]), [@g] >= 0.02 * _total)
VAR _w = TOPN(1, _t, [@y], ASC)
VAR _name = MAXX(_w, 'Dim Payer'[Payer])
VAR _y = MAXX(_w, [@y])
RETURN IF(ISEMPTY(_w), "No payer data in selection.",
_name & " has the lowest collection yield at " & FORMAT(_y, "0.0%") & ", " & FORMAT(ABS(_y - [Network Yield]) * 100, "0.0") & " pts below the network (" & FORMAT([Network Yield], "0.0%") & ").")
```

### Insight: Denials

```dax
Insight: Denials =
IF(ISBLANK([Denied Charges]), "No denied charges in selection.",
"Denied charges total " & FORMAT([Denied Charges] / 1000, "$#,0") & "K (" & FORMAT([Denied Charges % of Gross], "0.0%") & " of gross); " & FORMAT([Denial Write-off Rate], "0%") & " of that value was written off.")
```

### Insight: Open Balance

```dax
Insight: Open Balance =
IF(ISBLANK([Gross Charges]), "No data in selection.",
"Derived open balance is " & FORMAT([Open Balance (Derived)] / 1000000, "$#,0.00") & "M. Source-reported AR is " & FORMAT([Reported AR] / 1000000, "$#,0.00") & "M and does not reconcile (definition to be confirmed).")
```

### Data Caveat

```dax
Data Caveat =
"Training dataset. Service dates run " & [Service Window] & "; billing volume falls sharply after Jan 2020 (cause unconfirmed - possible extract cut-off), so later months are not comparable. Dec 2019 is a partial month."
```
