# Power BI Input Inspection Summary

## Source Location

Inputs were inspected from the S3-backed project area mapped from the E drive:

- `s3://aventdtlkps3stg01/workspace_cohww/workspace_cohww_wwip/wwip_team_projects/Parth/Smart Cover Sensor/`

Vendor folders found:

- `ADS/`
- `SmartCover/`
- `USCubed/`
- `References/`

## High-Level Takeaway

The three vendor Power BI projects are useful reference inputs, but they should not be converted one-for-one into the final dashboard.

- `ADS` and `SmartCover` are structurally similar and appear to share a common data-quality dashboard pattern
- `USCubed` is more specialized and contains a different detail flow and different underlying quality tables
- All three should be treated as source material for one normalized HTML dashboard

## Vendor Inventory

### ADS

- Power BI project: `Data Quality Tracker- ADS.pbip`
- Pages: 10
- Visuals: 70
- Common page names:
  - `Week level trend`
  - `Monthly Level Trend`
  - `Detail`
  - `Duplicate of Detail`
  - `Report`
- Key tables:
  - `A_LONG_YRyyW_AllSCsites`
  - `Detail_DQS_Components_AllSCsites`
  - `Manholes`
  - `wwip_api_ads`
  - `wwip_api_ads_site_metadata`

### SmartCover

- Power BI project: `Data Quality Tracker- SmartCover.pbip`
- Pages: 7
- Visuals: 36
- Common page names:
  - `Week level trend`
  - `Monthly Level Trend`
  - `Detail`
  - `Report`
- Key tables:
  - `A_LONG_YRyyW_AllSCsites`
  - `Detail_DQS_Components_AllSCsites`
  - `Manholes`
  - `wwip_api_smartcover`
  - `wwip_api_smartcover_site_metadata`

### USCubed

- Power BI project: `Data Quality Tracker- US3.pbip`
- Pages: 4
- Visuals: 32
- Common page names:
  - `US3_Sensor_Summary`
  - `Detail_US3_Report`
  - `Detail_timestamp`
  - `Definition`
- Key tables:
  - `Manholes`
  - `dqr_us_cubed_detailed_diagnostics`
  - `dqr_us_cubed_maintenance_schedule`
  - `dqr_us_cubed_weekly_quality`
  - `wwip_api_uscubed_site_metadata`
  - `wwip_uscubed_api_and_historical`

## Shared / Repeated Patterns

- `Manholes` appears across all three vendors
- KPI cards, slicers, combo charts, and detail tables are recurring visual patterns
- `ADS` and `SmartCover` appear to share the same general weekly/monthly/detail reporting logic

## Source Path Pattern

The Power BI semantic models reference Windows `E:\...` paths such as:

- `E:\processed\api_vendors\ads\...`
- `E:\processed\api_vendors\smartcover\...`
- `E:\processed\api_vendors\uscubed\...`
- `E:\processed\data_quaility_checker\...`
- `E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv`

For this project, these should be checked against the S3-backed storage rather than assumed to be locally mounted.

## Reference Screenshots

Downloaded to:

- [References](/Users/parthsharma/Projects/COH/Sensor%20Analytics/vendor-inspect/References)

Visual references observed:

- SmartCover monitoring map view
- SmartCover quality-tracking bar views
- USCubed quality-tracking view

## Recommended Direction

Use the Power BI projects to:

1. Extract report/page structure
2. Extract schema and source mappings
3. Normalize the three vendor models into one canonical dashboard model
4. Build a consolidated HTML dashboard with:
   - overview map
   - vendor summary
   - search
   - site/basin drilldown
   - historical trends
   - CSV export

Do not default to cloning every Power BI page into HTML.
