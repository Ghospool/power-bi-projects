# Data dictionary (Power BI model tables in `data/`)

| Table | Grain | Rows | Fields |
|---|---|---|---|
| `DimProvince` | one per province | 10 | Province, ProvinceCode, Region, SortOrder, TotalFarms2021 |
| `DimRegion` | one per region (Atlantic provinces grouped) | 7 | Region |
| `FactCD` | census division | 198 | DGUID, CensusDivision, Province, TotalFarms, GISFarms, VariableRateFarms, AutoSteerFarms, DroneFarms, SoilTestFarms, GrainFarms, DairyFarms, PoultryFarms, FruitFarms, VegetableFarms, GreenhouseFarms |
| `FactTechProvince` | province × technology | 80 | Province, Technology, FarmsReporting, IsPrecisionComposite (1 = GIS or variable-rate) |
| `FactFarmTypeProvince` | province × farm type | 110 | Province, FarmType, FarmGroup (Grain & oilseed / Horticulture / etc.), Farms |
| `FactRevenueClass` | region × revenue class | 42 | Region, RevenueClass, RevenueClassOrder, IsLargeFarm (1 = $500k+), Farms |
| `FactIncomePanel` | province × year (2011–2023) | 130 | Province, Year, RealizedNetIncome_k, NetCashIncome_k, CashReceipts_k (CAD thousands) |
| `RegressionResults` | model × term | 14 | Model, Outcome, N, RSquared, Term, Coefficient, StdError, PValue |

Notes: blank cells are Statistics Canada suppressed values, not zeros. Atlantic provinces are grouped in `FactRevenueClass` because the Farm Financial Survey does not publish them individually. Source tables are listed in the README.
