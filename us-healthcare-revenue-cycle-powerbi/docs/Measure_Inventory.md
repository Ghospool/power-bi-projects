# Measure Inventory (63 measures, table `Key Measures`)

All measures carry a format string and display folder. Original measures are superseded (see Change Log for the mapping).

| Folder | Measure | Definition | Purpose |
|---|---|---|---|
| 1. Core Financials | Gross Charges | `SUM('Fact Billing'[Gross Charge])` | Total billed charges before adjustments (the original report labelled this 'Total Expenses'). |
| 1. Core Financials | Total Adjustments | `SUM('Fact Billing'[Adjustment])` | Dollars removed from charges that will not be collected (contractual, denial, write-off, other). |
| 1. Core Financials | Insurance Payments | `SUM('Fact Billing'[Insurance Payment])` |  |
| 1. Core Financials | Patient Payments | `SUM('Fact Billing'[Patient Payment])` |  |
| 1. Core Financials | Total Payments | `[Insurance Payments] + [Patient Payments]` | Cash collected from payers and patients. |
| 1. Core Financials | Open Balance (Derived) | `[Gross Charges] - [Total Adjustments] - [Total Payments]` | Gross charges less adjustments less payments. Reconcilable by construction; preferred over source AR until its definition is confirmed. |
| 1. Core Financials | Reported AR | `SUM('Fact Billing'[AR])` | Accounts receivable exactly as supplied in the source file. Does not reconcile to the derived open balance. |
| 1. Core Financials | Reported AR vs Derived Variance | `[Reported AR] - [Open Balance (Derived)]` |  |
| 2. Performance Ratios | Collection Yield | `DIVIDE([Total Payments], [Gross Charges])` | Total payments divided by gross charges. |
| 2. Performance Ratios | Net Collection Rate | `DIVIDE([Total Payments], [Gross Charges] - [Total Adjustments])` | Total payments divided by collectible charges (gross less adjustments). |
| 2. Performance Ratios | Adjustment Rate | `DIVIDE([Total Adjustments], [Gross Charges])` |  |
| 2. Performance Ratios | Open Balance % of Gross | `DIVIDE([Open Balance (Derived)], [Gross Charges])` |  |
| 2. Performance Ratios | Patient Share of Payments | `DIVIDE([Patient Payments], [Total Payments])` |  |
| 2. Performance Ratios | Insurance Share of Payments | `DIVIDE([Insurance Payments], [Total Payments])` |  |
| 3. Leakage & Denials | Contractual Adjustments | `CALCULATE([Total Adjustments], 'Dim Transaction'[Adjustment Reason] = "Contractual")` | Expected, contract-driven write-downs. |
| 3. Leakage & Denials | Denial Adjustments | `CALCULATE([Total Adjustments], 'Dim Transaction'[Adjustment Reason] = "Denial")` |  |
| 3. Leakage & Denials | Other Adjustments | `[Total Adjustments] - [Contractual Adjustments] - [Denial Adjustments]` | All adjustments that are neither contractual nor denial, including adjustments recorded on bill, invoice and payment lines. |
| 3. Leakage & Denials | Denied Charges | `CALCULATE([Gross Charges], 'Dim Transaction'[Adjustment Reason] = "Denial")` |  |
| 3. Leakage & Denials | Denied Charges % of Gross | `DIVIDE([Denied Charges], [Gross Charges])` |  |
| 3. Leakage & Denials | Denial Write-off Rate | `DIVIDE([Denial Adjustments], [Denied Charges])` | Share of denied charges that were written off. |
| 3. Leakage & Denials | Controllable Leakage | `[Denial Adjustments] + [Other Adjustments]` | Adjustments other than contractual; the pool management can influence. |
| 3. Leakage & Denials | Controllable Leakage % of Gross | `DIVIDE([Controllable Leakage], [Gross Charges])` |  |
| 3. Leakage & Denials | Waterfall Value | `SWITCH(     SELECTEDVALUE('Waterfall Step'[Order]),     1, [Gross Charges],     2, -[Contractual Adjustments],     3, -[Denial Adjustments],     4,...` | Signed value per waterfall step. The chart's automatic total equals the derived open balance. |
| 3. Leakage & Denials | Cumulative Open Balance % (CPT Group) | `VAR _cur = [Open Balance (Derived)] VAR _t = ALLSELECTED('Dim CPT'[CPT Group]) RETURN DIVIDE(     SUMX(FILTER(_t, [Open Balance (Derived)] >= _cur)...` | Pareto line: cumulative share of open balance, CPT groups ranked descending. |
| 4. Volume & Productivity | Procedure Units | `SUM('Fact Billing'[CPT Units])` |  |
| 4. Volume & Productivity | Billing Lines | `COUNTROWS('Fact Billing')` |  |
| 4. Volume & Productivity | Active Patients | `DISTINCTCOUNT('Fact Billing'[Patient Key])` |  |
| 4. Volume & Productivity | Active Providers | `DISTINCTCOUNT('Fact Billing'[Provider Key])` |  |
| 4. Volume & Productivity | Active FTE | `SUMX(     VALUES('Dim Provider'[Provider Key]),     IF(CALCULATE(COUNTROWS('Fact Billing')) > 0, CALCULATE(MAX('Dim Provider'[FTE]))) )` | Sum of FTE for providers with billing activity in the current filter context. |
| 4. Volume & Productivity | Payments per Active FTE | `DIVIDE([Total Payments], [Active FTE])` |  |
| 4. Volume & Productivity | Gross Charge per Unit | `DIVIDE([Gross Charges], [Procedure Units])` |  |
| 4. Volume & Productivity | Payments per Patient | `DIVIDE([Total Payments], [Active Patients])` |  |
| 5. Time Intelligence | Gross Charges PM | `CALCULATE([Gross Charges], PREVIOUSMONTH(DimDate[Date]))` |  |
| 5. Time Intelligence | Gross Charges MoM % | `DIVIDE([Gross Charges] - [Gross Charges PM], [Gross Charges PM])` |  |
| 5. Time Intelligence | Total Payments PM | `CALCULATE([Total Payments], PREVIOUSMONTH(DimDate[Date]))` |  |
| 5. Time Intelligence | Total Payments MoM % | `DIVIDE([Total Payments] - [Total Payments PM], [Total Payments PM])` |  |
| 5. Time Intelligence | Collection Yield PM | `CALCULATE([Collection Yield], PREVIOUSMONTH(DimDate[Date]))` |  |
| 5. Time Intelligence | Collection Yield MoM (pts) | `[Collection Yield] - [Collection Yield PM]` | Percentage-point change in yield versus prior month. |
| 5. Time Intelligence | Collection Yield 3M Rolling | `VAR _p = DATESINPERIOD(DimDate[Date], MAX(DimDate[Date]), -3, MONTH) RETURN DIVIDE(CALCULATE([Total Payments], _p), CALCULATE([Gross Charges], _p))` |  |
| 5. Time Intelligence | Charges by Post Date | `CALCULATE([Gross Charges], USERELATIONSHIP('Fact Billing'[Post Date], DimDate[Date]))` | Gross charges attributed to the date they were posted rather than serviced. |
| 5. Time Intelligence | Average Posting Lag (Days) | `AVERAGE('Fact Billing'[Posting Lag (Days)])` |  |
| 5. Time Intelligence | Lines Posted Before Service | `CALCULATE(COUNTROWS('Fact Billing'), 'Fact Billing'[Posting Lag (Days)] < 0)` |  |
| 6. Benchmarking & Scenario | Network Yield | `CALCULATE(     [Collection Yield],     REMOVEFILTERS('Dim Payer'), REMOVEFILTERS('Dim Location'), REMOVEFILTERS('Dim Provider'), REMOVEFILTERS('Dim...` | Collection yield for the whole network under the current date and patient filters; the benchmark for payer, site, provider and service comparisons. |
| 6. Benchmarking & Scenario | Yield Gap vs Network (pts) | `[Collection Yield] - [Network Yield]` |  |
| 6. Benchmarking & Scenario | Best Payer Yield | `MAXX(ALL('Dim Payer'[Payer]), [Collection Yield])` | Highest collection yield among payers; the scenario benchmark. |
| 6. Benchmarking & Scenario | Scenario Additional Collections | `VAR _bench = [Best Payer Yield] RETURN [Gap Closure % Value] * SUMX(     VALUES('Dim Payer'[Payer]),     [Gross Charges] * MAX(0, _bench - [Collect...` | ILLUSTRATIVE: extra collections if each payer closed the selected share of its yield gap to the best payer. Not a forecast. Part of the gap is contract-driven and not recoverable. |
| 6. Benchmarking & Scenario | Scenario Yield | `DIVIDE([Total Payments] + [Scenario Additional Collections], [Gross Charges])` |  |
| 6. Benchmarking & Scenario | Scenario Uplift (pts) | `[Scenario Yield] - [Collection Yield]` |  |
| 7. Exception Flags | Yield Status | `IF(     ISBLANK([Gross Charges]), BLANK(),     IF([Yield Gap vs Network (pts)] < -0.03, "Below network",     IF([Yield Gap vs Network (pts)] > 0.03...` | Flags entities more than 3 percentage points from the network yield. |
| 7. Exception Flags | Yield Status Color | `IF(     [Yield Gap vs Network (pts)] < -0.03, "#C8453D",     IF([Yield Gap vs Network (pts)] > 0.03, "#2E9E6B", "#5B6B7F") )` | Hex colour for conditional formatting. |
| 8. Data Quality | Fact Rows | `COUNTROWS('Fact Billing')` |  |
| 8. Data Quality | Adjustment Errors Repaired | `CALCULATE(COUNTROWS('Fact Billing'), 'Fact Billing'[Adjustment Error] = TRUE())` | Rows whose Adjustment value was '#NUM!' in the source; set to 0 and kept (original model dropped them silently). |
| 8. Data Quality | Rows Without Service Date | `CALCULATE(COUNTROWS('Fact Billing'), ISBLANK('Fact Billing'[Service Date]))` |  |
| 8. Data Quality | AR Rows Reconciling | `SUMX(     'Fact Billing',     IF(ABS('Fact Billing'[AR] - ('Fact Billing'[Gross Charge] - 'Fact Billing'[Adjustment] - 'Fact Billing'[Insurance Pay...` |  |
| 8. Data Quality | AR Rows Reconciling % | `DIVIDE([AR Rows Reconciling], [Fact Rows])` |  |
| 8. Data Quality | Negative AR Lines | `CALCULATE(COUNTROWS('Fact Billing'), 'Fact Billing'[AR] < 0)` |  |
| 8. Data Quality | Service Window | `FORMAT(CALCULATE(MIN('Fact Billing'[Service Date]), ALL(DimDate)), "d mmm yyyy") & " to " & FORMAT(CALCULATE(MAX('Fact Billing'[Service Date]), ALL...` |  |
| 9. Narrative | Insight: Collections | `IF(ISBLANK([Gross Charges]), "No data in selection.", "Collected " & FORMAT([Total Payments], "$#,0.0,,") & "M of " & FORMAT([Gross Charges], "$#,0...` |  |
| 9. Narrative | Insight: Weakest Payer | `VAR _total = [Gross Charges] VAR _t = FILTER(ADDCOLUMNS(ALLSELECTED('Dim Payer'[Payer]), "@y", [Collection Yield], "@g", [Gross Charges]), [@g] >= ...` |  |
| 9. Narrative | Insight: Denials | `IF(ISBLANK([Denied Charges]), "No denied charges in selection.", "Denied charges total " & FORMAT([Denied Charges], "$#,0,") & "K (" & FORMAT([Deni...` |  |
| 9. Narrative | Insight: Open Balance | `IF(ISBLANK([Gross Charges]), "No data in selection.", "Derived open balance is " & FORMAT([Open Balance (Derived)], "$#,0.0,,") & "M. Source-report...` |  |
| 9. Narrative | Data Caveat | `"Training dataset. Service dates run " & [Service Window] & "; billing volume falls sharply after Jan 2020 (cause unconfirmed - possible extract cu...` |  |
