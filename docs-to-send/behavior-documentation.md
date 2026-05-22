# Power BI Behavior Documentation
## Source: SmartCover, ADS, USCubed — Extracted from .pbix Layout JSON

This document captures everything derived from cracking the .pbix files that cannot be read from TMDL or visual.json alone.

---

## 1. No Bookmarks. No Drillthrough. Anywhere.

Confirmed across all three reports. Zero bookmarks, zero drillthrough pages.

- Pages are navigated by clicking the page tab strip only
- There are no right-click drillthrough paths
- Clicking a visual does NOT navigate to a different page
- There is no cross-page filter propagation

**HTML implication:** Navigation between views is entirely our design to make. The PBI reports give no drillthrough contract to honor.

---

## 2. Header actionButtons Are Purely Decorative

Every report has a large actionButton spanning the top of each page (the blue title bar). These have:

- No action target configured
- No bookmark toggle
- No page navigation
- No URL

They are styled text boxes only. The `visualLink` property is present but has no destination.

**HTML implication:** Render as a styled `<header>` element. No click behavior needed.

---

## 3. Cross-Filter Behavior: All Visuals on a Page Are Connected

Every visual on every page has `drillFilterOtherVisuals: true`.

**What this means in practice:**

- Clicking a bar segment in the weekly trend chart (e.g. the red "Critical" bar for YR26W10) will cross-filter ALL other visuals on that page to show only that week and class
- KPI cards update their counts in response
- The pivot matrix rows highlight matching values
- Slicers reflect the filtered state

**However:** This is same-page only. Navigating to a different page resets context. There is no state carried between pages.

**SmartCover/ADS specific:** The KPI cards on the Detail page are filtered by both `Class` (hardcoded: Good, Moderate, or Critical) AND `WeekKey`. When you click a bar in the trend chart, the WeekKey filter updates dynamically, and the cards show the count for their respective class in that week.

**USCubed specific:** The matrix cell background color is computed by the `Matrix_Cell_BG` DAX measure — it is NOT conditional formatting applied by Power BI's rules UI. The measure itself returns a hex color string based on DQS value and maintenance flag.

---

## 4. Map Visual: Mapbox Visual v1.6.0.1 (Not ArcGIS, Not Leaflet)

The custom visual `PBI_CV_EB3A4088_75C5_4746_9D8B_255A7B7ECD6D` is **Mapbox Visual v1.6.0.1**.

Capabilities: circle, heatmap, choropleth, cluster layers.

### SmartCover / ADS — Detail page map bindings
- **Location**: `Manholes.LONGITUDE`, `Manholes.LATITUDE`
- **Color field**: `A_LONG_YRyyW_AllSCsites.WeekClass` (aggregation fn=3 / min)
- **Filters**: Excludes null LONGITUDE/LATITUDE rows; filtered by Year + Week from `Detail_DQS_Components`
- **Effect**: Each manhole dot colored by its DQS class for the selected week (Good=green, Moderate=yellow, Critical=red, No_Data=black)

### USCubed — Detail_US3_Report map bindings
- **Location**: `Manholes.LONGITUDE`, `Manholes.LATITUDE`
- **Color field**: `dqr_us_cubed_weekly_quality.class` (aggregation fn=4 / count)
- **Filters**: Null lat/lon excluded; TopN weekkey filter (latest week)
- **Effect**: Sensor dots on Houston map colored by current-week DQS class

**HTML implication:** Replace Mapbox custom visual with Leaflet. Use CircleMarker per sensor, color by current DQS class. Coordinates come from the Manholes table (available in the Manholes.csv on S3).

---

## 5. Slicer Inventory by Page

### SmartCover / ADS — Detail page slicers
| Slicer field | Behavior |
|---|---|
| `site_name` | Multi-select; filters all visuals on page |
| `WeekKey` / `MonthYear` | Single or multi-select; filters trend chart and KPI cards |

### USCubed — Detail_US3_Report slicers
| Slicer field | Behavior |
|---|---|
| `SERVICE_AR` | Service area filter (from Manholes) |
| `METERBASIN` | Meter basin filter (from Manholes) |
| `site_name` | Individual sensor filter |
| `weekkey` | Week selection (dropdown, descending order) |

### USCubed — Detail_timestamp slicers
| Slicer field | Behavior |
|---|---|
| `SERVICE_AR` | Same as above |
| `METERBASIN` | Same as above |
| `weekkey` | Week selection |
| `site_name` | Sensor filter |

**HTML implication:** For USCubed detail view, SERVICE_AR and METERBASIN are the primary geographic filter hierarchy. These are manhole attributes that group sensors into operational zones. These must be populated from the Manholes table to drive map and chart filtering.

---

## 6. Pivot Matrix Behavior (Detail page)

### SmartCover / ADS
- Rows: `site_name` (sensor identifier)
- Columns: `WeekKey` (Top 50 most recent weeks)
- Values: Average DQS
- Inverted categorical filter excludes certain legacy WeekKeys
- Clicking a row cross-filters the trend chart on the same page (via drillFilterOtherVisuals)

### USCubed
- Rows: `site_name`
- Columns: `weekkey` (Top 100 weeks)
- Values: Sum of `dqs` (colored by Matrix_Cell_BG measure)
- Cell background colors:
  - `#6F42C1` = maintenance scheduled this week
  - `#E74C3C` = DQS ≤ 75 (Critical)
  - `#F1C40F` = 75 < DQS < 90 (Moderate)
  - `#2ECC71` = 90 ≤ DQS ≤ 100 (Good)
  - `#1E8449` = DQS > 100 (data anomaly / over-count)
  - `#000000` = DQS = 0 or blank (No Data)

**HTML implication:** The matrix is the core of the detail view. Build as a scrollable grid. For USCubed, replicate the 6-color cell background logic directly from the DAX measure definition.

---

## 7. KPI Card Behavior on Detail Pages

### SmartCover / ADS — Detail page KPI cards
- Count of sensors (total, no class filter)
- Count of sites with Class = "Good" (hardcoded filter, updates when weekkey slicer changes)
- Count of sites with Class = "Moderate" (same)
- Count of sites with Class = "Critical" (same)
- % flatline readings (from Detail_DQS_Components)
- % spike readings (from Detail_DQS_Components)

### USCubed — Detail_US3_Report KPI cards
- Count of sensors (`dqr_us_cubed_weekly_quality.site_id`, filtered to selected week)
- % spikes (`dqr_us_cubed_detailed_diagnostics.spike_pct`)
- % flatlines
- % data completeness

---

## 8. Python Visual (Uptime Cohort Page)

The Python script is embedded in the DataModel (.abf binary), not in the Layout JSON. Content cannot be extracted from the pbix without running Analysis Services.

**Known behavior from the ADS notebook source:**
- Groups sensors by installation cohort (monthly or quarterly buckets)
- Plots 4-week rolling average uptime per cohort
- Shows fleet mean line (bold)
- P10–P90 ribbon band showing spread
- Individual cohort lines with data labels at the latest point
- Target reference line at 95% uptime

**HTML implication:** This is a custom analytics view, not a standard chart. Replicate with Chart.js line chart: one line per cohort (grouped by install quarter), fleet mean overlay, shaded P10-P90 band. This is a lower-priority page — build after the core overview and detail views.

---

## 9. Color Standards (Confirmed from DAX + Theme)

All three reports use the same DQS classification colors:

| Class | DQS Range | Hex Color |
|---|---|---|
| Good | ≥ 90 | `#2ECC71` (green) |
| Moderate | 75 – 89.9 | `#F1C40F` (yellow) |
| Critical | 1 – 74.9 | `#E74C3C` (red) |
| No Data | 0 or blank | `#000000` (black) |
| Maintenance | USCubed only | `#6F42C1` (purple) |
| Data anomaly | DQS > 100 | `#1E8449` (dark green) |

The report theme is "CityPark" with a base theme of CY18SU07.

---

## 10. Week Trend Chart Behavior

Same structure in SmartCover, ADS, and (with minor difference) USCubed.

- Visual type: `lineClusteredColumnComboChart`
- X-axis: WeekKey (sorted ascending)
- Column bars: Count of sensors per class (stacked or grouped)
- USCubed adds a second Y-axis: Count of site_id as a line overlay (total sensor count trend)
- Bar labels enabled (count shown on top of each segment)
- Filtered to Top 40–50 most recent WeekKeys
- Specific weeks may be excluded (e.g. YR26W15 excluded in SmartCover)

---

## 11. Report / Definition Pages

Both SmartCover ("Report") and USCubed ("Definition") have a pure reference page:
- Contains a textbox with key metric definitions
- Contains an image (screenshot)
- No interactive visuals
- Not configured as a tooltip page (no tooltip binding on any visual)

**HTML implication:** Add a "Definitions" section or modal to the HTML dashboard with the same content. It is not a tooltip — it is a static reference page.

---

## 12. Data Completeness Metric Difference

| Vendor | Interval | Field name |
|---|---|---|
| ADS | 10-minute | `uptime_10m_pct` |
| SmartCover | 10-minute | `uptime_10m_pct` |
| USCubed | 15-minute | `uptime_15m_pct` |

All three calculate completeness as observed valid readings / expected readings for the week, expressed as a percentage.

---

## 13. What the HTML Dashboard Does NOT Need to Replicate

- Page tab navigation (replace with sidebar/routing)
- actionButton header visuals (replace with styled `<header>`)
- Duplicate hidden pages (Duplicate of Detail, Page 3, hidden Uptime_Trend_Cohort)
- The Mapbox licensed custom visual (replace with Leaflet)
- Power BI's built-in filter pane UI
- Report-level filter pane (not used in any of these reports)
