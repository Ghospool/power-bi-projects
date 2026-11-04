# Dashboard blueprint: Is AI Breaking the Career Ladder?

Theme: import AI_Career_Ladder_Theme.json (View > Themes > Browse for themes).
Tables to load (Get data > Text/CSV): DimOccupation, FactOccupation, FactOccupationYear, FactTierYear, RegressionResults, BootstrapResults.
Relationships: DimOccupation[OccupationKey] to FactOccupation[OccupationKey] and FactOccupationYear[OccupationKey], one to many, single direction.
Add a blank table named _Measures and paste each measure from Measures.dax.
Weights: BaselineWeight is cumulative survey weight (2015-19), used only for weighting, not a headcount.

## Page 1: The headline
- Title: "Where AI does more of the work, fewer young workers are employed"
- Cards: [Headline Gap (pts)], [Occupations in view]
- Clustered bar: Axis = FactOccupation[ExposureTier] (sort Least, Middle, Most), Values = [Entry Share Change (pts)]. Colour the Most exposed bar with #9B2335.
- Text card: [Headline Text]
- Footnote text box: "US CPS (IPUMS), Anthropic Economic Index. Association, not proof of causation."

## Page 2: Trend by exposure tier
- Line chart: Axis = FactTierYear[Year], Legend = FactTierYear[ExposureTier], Values = [Tier Index]. Base 100 = 2015-19 average. Note 2026 is Jan to Aug.
- Annotation text: "Most exposed fell to about 91 vs about 98 for least exposed."

## Page 3: Occupation explorer
- Slicers: DimOccupation[MajorGroup], DimOccupation[job_zone_band], FactOccupation[ExposureTier]
- Scatter: X = FactOccupation[ObservedExposure] (average), Y = FactOccupation[EntryShareChangePts] (average), Size = FactOccupation[BaselineWeight], Details = DimOccupation[Occupation]. Add trend line.
- Table: Occupation, Major group, Entry share baseline and recent, change, exposure, automation share.
- Tooltip page: [Entry Share Baseline], [Entry Share Recent], [Avg Automation Share].

## Page 4: How AI is used (the null result)
- Clustered bar: Axis = FactOccupation[AutomationTier], Values = [Entry Share Change (pts)]. Message: "Delegating vs collaborating with AI makes no visible difference."
- Cards: [Wild Bootstrap p (exposure)], [Wild Bootstrap p (automation)]

## Page 5: Robustness
- Table/forest: RegressionResults filtered to Variable = observed_exposure. Use error bars (CILow, CIHigh) on a scatter with Y = Specification, X = CoefPtsPerSD, or a table with conditional formatting.
- Slicer: RegressionResults[Variable]
- Note: placebo row shows the pre-period trend is about a third the size and not significant.

## Page 6: Method and limits (no slicers)
Text boxes: question, data (IPUMS CPS 2015 to Aug 2026; Anthropic Economic Index; O*NET 31.0; Census OCC2010 crosswalk), method (weighted least squares, clustered by SOC major group, wild bootstrap), limits (global usage data from one AI product, US only, association not causation, few clusters).
Attribution: IPUMS CPS (Flood et al.), Anthropic Economic Index (CC-BY 4.0), O*NET (CC BY 4.0).

## Before publishing
Use only the aggregated CSVs in this folder. Do not publish IPUMS microdata files.
