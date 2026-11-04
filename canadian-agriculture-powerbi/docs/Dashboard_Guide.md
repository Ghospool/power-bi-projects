# Dashboard guide

Six-page Power BI report, 16:9 canvas (1280 × 720), custom theme [`powerbi/AgTech_Report_Theme.json`](../powerbi/AgTech_Report_Theme.json). Page-by-page wireframes using real model values are in [`powerbi/PowerBI_Page_Layouts.html`](../powerbi/PowerBI_Page_Layouts.html) (open in a browser).

| Page | Purpose | Main visuals |
|---|---|---|
| 1. Overview | Headline answer | 4 KPI cards, adoption-by-province bar chart (BC highlighted), takeaways text, Region and Province slicers |
| 2. Crop Mix vs Farm Size | Test the farm-size story | Scatter of 198 census divisions with trend line, combo chart (large-farm share vs. adoption), two KPI cards |
| 3. Technology & Farm Mix | What is adopted where | Heat-mapped technology matrix, top-6 technology bars, 100% stacked farm-group bars |
| 4. BC anomaly | Gap not explained by crop mix | Gap-vs-expectation bar chart by province, BC census-division table (actual, expected, gap) |
| 5. Profitability | Does adoption pay? | Correlation-by-year line, margin lines by province, adoption-vs-margin scatter, single-year vs panel column chart |
| 6. Model Results | Evidence | Regression results table |

**Model design:** star schema. `DimProvince` and `DimRegion` filter the fact tables; provinces and census divisions are the grains of the technology/farm-type facts and the income panel. Navigation uses action buttons on every page; pages 1–5 also carry Region and Province slicers.
