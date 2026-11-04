# Build process

1. **Frame the question.** Test the "big farms adopt more technology" narrative against crop mix, using public data.
2. **Source data.** Download four Statistics Canada tables (technology use, farm type, financial structure by revenue class, net farm income). See the README for table numbers.
3. **Clean and join (Excel).** Join technology and farm-type tables on DGUID at census-division level. Drop divisions with suppressed values or fewer than 10 farms: 283 → 198. Build province summaries and the 2011–2023 income panel (130 province-years). Calculation sheets live in the research workbook (not published).
4. **Model (Excel, then R).** First pass with LINEST, then cross-checked and extended in R: baseline OLS, province fixed effects, horticulture control (BC test), single-year profitability test, year-FE panel. Results exported to `data/RegressionResults.csv`.
5. **Design the Power BI model.** Star schema: `DimProvince` and `DimRegion` over the fact tables in `data/`.
6. **Wireframe.** One page per question, 1280 × 720, using real values (`powerbi/PowerBI_Page_Layouts.html`).
7. **Build six pages.** Each has an action title stating the finding, a source line, Region and Province slicers (pages 1–5), and navigation buttons.
8. **Validate.** Recompute headline figures (r = 0.81, n = 198, R² = 0.661) independently from the model tables; compare dashboard numbers to the report.
9. **Document.** Written report, methodology, data dictionary, this repo.
