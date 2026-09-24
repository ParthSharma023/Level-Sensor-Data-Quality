# PBI → HTML Review: Detail

**Reviewed:** 2026-06-16  
**PBI canvas:** 1280×720  
**HTML file:** index.html  
**PBIP page GUID:** f9444d1160dd00b75b89

---

## Filters Applied in PBI

Every filter at every level must be reflected in `gen_data.py` or the HTML JS.

| Level | Table.Column | Condition | In gen_data.py? | In HTML JS? | Notes |
|---|---|---|---|---|---|
| Report | wwip_api_ads_site_metadata.status | == 0 | ❌ Missing | N/A | Excludes decommissioned sensors globally |
| Page | A_LONG_YRyyW_AllSCsites.site_name | NOT IN (null, 'WD102042') | ✅ EXCLUDE set | N/A | Correct |
| Visual (pivot) | A_LONG_YRyyW_AllSCsites.WeekKey | NOT IN ('YR26W13') | ❌ Missing | ❌ Missing | Week present in WEEKS array |
| Visual (pivot) | A_LONG_YRyyW_AllSCsites.WeekKey | TopN 50 (most recent) | ⚠️ Implicit | N/A | CSV likely only has recent weeks; cap to 50 in gen_data.py to match |
| Visual (combo) | wwip_api_ads.data_type | == 'LRDEPTH' | ✅ Correct | N/A | Correct |
| Visual (map) | Detail_DQS_Components.Week | == 10 (hardcoded) | N/A | N/A | PBI bug — map locked to week 10. HTML dynamic week is better; do NOT replicate |
| Visual (card-A) | A_LONG_YRyyW.DQS_Score_Class | == 'Good (≥90)' | N/A | ⚠️ Uses 'Good' | Class labels differ: PBI='Good (≥90)', HTML='Good' |
| Visual (cards B/C/D) | Detail_DQS_Components.weekkey | == 'YR26W20' (hardcoded) | N/A | N/A | PBI bug — KPI cards B/C/D locked to YR26W20. HTML dynamic approach is better; do NOT replicate |

---

## Cross-Filter Interactions

| Source | Target | Type | What it does in PBI | Implemented in HTML? | Gap |
|---|---|---|---|---|---|
| pivotTable (5a3ad6f8) | comboChart (2f3c0043) | DataFilter | Clicking a cell filters chart by **both site_name AND WeekKey** | ⚠️ Partial | Row-click selects site only — does not pass the clicked week to the chart. Chart shows full site history instead of that week's readings. |

---

## Slicer Audit

| Slicer | Field | Mode | Sort | selfFilter | syncGroup | HTML | Correct? |
|---|---|---|---|---|---|---|---|
| SERVICE_AR | Manholes.SERVICE_AR | Dropdown | default | false | none | `<select>` | ✅ |
| METERBASIN | Manholes.METERBASIN | Dropdown | default | **true** | none | `<select>` | ⚠️ selfFilter not wired — basin options should narrow when service area changes |
| site_name | Detail_DQS_Components.site_name | Dropdown | default | **true** | none | `<select>` + `refreshSiteDropdown()` | ✅ Partially — site list re-filters on svc/basin change |
| Class | A_LONG_YRyyW.Class | **Dropdown** | default | false | Class | Chip buttons | ⚠️ PBI uses a dropdown; HTML uses toggle chips. Functionally equivalent but visually different. Chips are arguably better UX. |
| WeekKey | A_LONG_YRyyW.WeekKey | Dropdown | **Descending** | false | WeekKey | `<select>` reversed | ✅ `[...WEEKS].reverse()` matches descending sort |

---

## Conditional Formatting Audit (Pivot Table)

PBI uses solid background colors per cell based on the `Class` column:

| Class | PBI Background | HTML Background | PBI Text | HTML Text | Match? |
|---|---|---|---|---|---|
| Good | `#73B761` (solid) | `rgba(56,190,164,0.18)` (tint) | default white | `#5dd4be` | ❌ Different color + opacity |
| Moderate | `#ECC846` (solid) | `rgba(226,170,48,0.18)` (tint) | default white | `#e2b030` | ❌ Different color + opacity |
| Critical | `#FD625E` (solid) | `rgba(219,75,61,0.18)` (tint) | default white | `#f07068` | ❌ Different color + opacity |
| No Data | `#000000` (solid black) | `rgba(120,154,184,0.08)` (tint) | default white | `#7c9ab8` | ❌ Wrong — PBI shows black cell |

Subtotals: **disabled** in PBI (`rowSubtotals: false, columnSubtotals: false`). HTML has no subtotals. ✅

---

## Visual Inventory vs HTML

| # | PBI Type | Fields / Label | In HTML? | Gap |
|---|---|---|---|---|
| 1 | actionButton | Title banner "Data Quality Tracking for ADS Level Sensor" | ⚠️ | `<h1>` says "ADS Data Quality Tracker" — text differs |
| 2 | card | Last Refresh DateTime | ✅ | `window.LAST_REFRESH` — correct |
| 3 | slicer (Dropdown) | Manholes.SERVICE_AR | ✅ | Correct |
| 4 | slicer (Dropdown) | Manholes.METERBASIN | ✅ | selfFilter gap only |
| 5 | card | COUNT(site_name) = total sensor count | ✅ | `#sensor-count` element — correct |
| 6 | slicer (Dropdown) | Detail_DQS_Components.site_name | ✅ | Correct |
| 7 | slicer (Dropdown / syncGroup=Class) | A_LONG_YRyyW.Class | ⚠️ | Chip buttons instead of dropdown — functionally OK |
| 8 | slicer (Dropdown / syncGroup=WeekKey) | A_LONG_YRyyW.WeekKey | ✅ | Correct |
| 9 | pivotTable | site_name × WeekKey, AVG(DQS) | ⚠️ | 3 gaps: cell-click cross-filter, wrong colors, YR26W13 not excluded |
| 10 | textbox | "Current Week:" label | ⚠️ | Label not shown in HTML — week shown in pill only |
| 11 | card | COUNT = "# Good" (DQS_Score_Class=='Good (≥90)', dynamic) | ⚠️ | HTML is dynamic by `S.week` which is better than PBI's inconsistent implementation |
| 12 | card | COUNT = "# Moderate" (WeekClass=='Moderate', hardcoded YR26W20) | ⚠️ | Same — HTML dynamic approach is better |
| 13 | card | COUNT = "# Critical" (WeekClass=='Critical', hardcoded YR26W20) | ⚠️ | Same |
| 14 | card | COUNT = "# No Data" (WeekClass=='No_Data', hardcoded YR26W20) | ⚠️ | Same |
| 15 | Custom map (PBI_CV) | Manholes.LON/LAT, WeekClass color | ⚠️ | HTML uses wwip_api_ads_site_metadata lat/lon — **wrong coordinate source** |
| 16 | card | Sum(data_completeness) = "% Data Completeness" | ✅ | `mc-comp` — correct |
| 17 | lineClusteredColumnComboChart | datetime, level (bars+line), manhole_depth (line) | ❌ | HTML uses line-only chart; PBI is a combo (clustered bars + lines) |
| 18–21 | actionButton ×4 | Info icon → PageNavigation → "Report" page | ⚠️ | Not in HTML — Report page out of scope; add when Report page is built |
| 22 | card | Sum(data_downtime) = "Downtime %" | ✅ | `mc-down` — correct |
| 23 | card | Sum(spike_pct) = "% of spikes" | ✅ | `mc-spike` — correct |
| 24 | card | Sum(flatline_pct) = "% of flatline readings" | ✅ | `mc-flat` — correct |

---

## Map Coordinate Source Discrepancy

PBI map visual binds to `Manholes.LONGITUDE` and `Manholes.LATITUDE` — GIS coordinates from `E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv`, keyed by `MH_NUMBER` which matches `site_name`.

HTML (`gen_data.py`) uses `wwip_api_ads_site_metadata.latitude` / `.longitude` — coordinates from the API vendor parquet files.

Both sources should yield similar coordinates for the same manhole, but they may diverge for newer installations or corrected survey data. The GIS source (`Manholes.csv`) is the authoritative city dataset. `gen_data.py` already reads `Manholes.csv` for SERVICE_AR and METERBASIN — should also pull LONGITUDE/LATITUDE from there instead.

---

## Data Pipeline Audit

| Check | Status | Detail |
|---|---|---|
| CSV source — A_LONG_YRyyW | ❌ | Reads local `A_LONG_YRyyW_AllADSsites.csv`; must be `E:\processed\data_quaility_checker\dqs_ads_output\A_LONG_YRyyW_AllADSsites.csv` |
| CSV source — Detail_DQS_Components | ❌ | Reads local `Detail_DQS_Components_AllADSsites.csv`; must be `E:\processed\data_quaility_checker\dqs_ads_output\Detail_DQS_Components_AllADSsites.csv` |
| Parquet discovery — wwip_api_ads | ❌ | `for i in range(4)` hardcoded; use `glob("E:\processed\api_vendors\ads\wwip_api_ads\*.parquet")` |
| Parquet discovery — wwip_api_ads_site_metadata | ❌ | Same issue |
| Report-level filter: status==0 | ❌ | Not applied; `meta` must be filtered to `status==0` before indexing |
| Page-level filter: exclude WD102042 | ✅ | `EXCLUDE={'WD102042', None}` correct |
| YR26W13 exclusion | ❌ | Must add to `EXCLUDE_WEEKS` and remove from `WEEKS` list |
| TopN 50 weeks | ⚠️ | CSV likely has fewer than 50 weeks; add `WEEKS = WEEKS[-50:]` as a safeguard |
| data_type filter (LRDEPTH) | ✅ | Correct |
| Map coordinates source | ⚠️ | Should use `Manholes.LONGITUDE/LATITUDE` (already read); currently uses `meta.latitude/longitude` |
| data.js staleness | ❌ | Generated 2026-05-21; today is 2026-06-16 — 26 days stale |

---

## PBI Inconsistencies — Do NOT Replicate in HTML

These are bugs or stale settings in the PBI report itself. The HTML's current behavior is better:

| Issue | PBI behavior | HTML behavior | Verdict |
|---|---|---|---|
| KPI cards B/C/D hardcoded week | Always show counts for YR26W20 | Dynamic — updates with S.week | ✅ HTML is correct |
| Map Week filter | Locked to Week==10 | Dynamic — shows current week class | ✅ HTML is correct |
| KPI card-A vs B/C/D inconsistency | card-A uses DQS_Score_Class; B/C/D use WeekClass from different table | All 4 use same logic | ✅ HTML is consistent |

---

## Prioritized Fix List

### 🔴 Must Fix — Data Correctness

1. **gen_data.py: Fix CSV paths** → point to `E:\processed\data_quaility_checker\dqs_ads_output\`
2. **gen_data.py: Fix parquet glob** → replace `range(4)` with `glob(".../*.parquet")`
3. **gen_data.py: Apply status==0 filter** → `meta = meta[meta['status'] == 0]` before `.set_index('site_name')`
4. **gen_data.py / HTML: Exclude YR26W13** → add to WEEKS exclusion logic; remove from `window.WEEKS`
5. **gen_data.py: Switch map coordinates to Manholes** → use `mh_idx['LONGITUDE']` / `mh_idx['LATITUDE']` instead of `meta['longitude']` / `meta['latitude']`; pull these columns in the `mh_idx` build

### 🔴 Must Fix — Broken Interaction

6. **index.html: Pivot cell-click cross-filter** → clicking a `<td>` in the pivot should set both `S.selSite` (from the row) AND `S.week` (from the column header) and call `renderChart()` filtered to that week's readings only

### 🟡 Should Fix — Visual Fidelity

7. **index.html: Pivot cell colors** → replace low-opacity tints with PBI's solid conditional colors:
   - Good: `#73B761`
   - Moderate: `#ECC846`
   - Critical: `#FD625E`
   - No Data: `#000000` background with white text

8. **index.html: Sensor chart type** → change from line-only to combo (clustered bar for level readings, line overlay for level trend, dashed line for manhole depth)

9. **index.html: Local assets** → move Leaflet, Chart.js, chartjs-plugin-datalabels from CDN to `assets/` folder

### 🟢 Nice to Have

10. **index.html: Title text** → "ADS Data Quality Tracker" → "Data Quality Tracking for ADS Level Sensor"
11. **index.html: "Current Week:" textbox label** → add small label above the KPI count cards
12. **index.html: METERBASIN selfFilter** → when service area changes, narrow meter basin options (currently only site dropdown narrows)
13. **info buttons** → add 4 info icon buttons next to metric cards (PageNavigation to Report page — link when Report page is built)
