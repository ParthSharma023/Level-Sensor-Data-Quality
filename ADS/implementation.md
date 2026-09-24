# ADS Detail Page — Implementation Plan

> Full gap report: [review-Detail.md](review-Detail.md) — produced by `/pbi-review Detail` on 2026-06-16. The prioritized fix list in that document is the authoritative source. This file summarizes the approach and execution order.

## Current State

`index.html` exists and covers the Detail page's core layout well. The main issues are:

1. **Data pipeline reads stale CSVs** from a local path (not E: drive) — so `data.js` is frozen at 2026-05-21.
2. **Sensor chart is wrong type** — currently a pure line chart; PBI uses a combo chart (clustered bars for level readings + line for manhole depth reference).
3. **All JS/CSS dependencies are CDN** — Leaflet, Chart.js, and chartjs-plugin-datalabels all load from `unpkg`/`jsdelivr`. This breaks in corporate environments and fails over `file://`.
4. **Action buttons** next to metric cards are missing (minor — they're PBI page-navigation to the "Report" page which is out of scope).
5. **Title text** differs slightly: current HTML says "ADS Data Quality Tracker"; PBI banner says "Data Quality Tracking for ADS Level Sensor."

---

## What Is Already Correct

| Feature | Status |
|---|---|
| 2-column layout (left: map + KPIs, right: pivot + chart) | ✅ Correct |
| 5 slicers (service area, meter basin, site, class, week) | ✅ Correct |
| Pivot table — Rows=site, Columns=WeekKey, Values=DQS with color coding | ✅ Correct |
| Leaflet map replacing the PBI custom visual (`PBI_CV_EB3A4088...`) | ✅ Correct |
| 4 KPI count cards (Good / Moderate / Critical / No Data) | ✅ Correct |
| 4 metric cards (Completeness / Downtime / Spikes / Flatline) | ✅ Correct |
| Page-level filter: exclude `WD102042` and null site names | ✅ Correct (in gen_data.py) |
| Weekly trend tab + Monthly trend tab | ✅ Correct |

---

## Gaps Found After Full Audit (previously missed)

These were uncovered by reading the full visual.json and report.json — not caught in the initial pass:

| # | Gap | Severity |
|---|---|---|
| A | **Report-level filter missing**: `wwip_api_ads_site_metadata.status == 0` applies to entire report. `gen_data.py` never filters by `status` — may include decommissioned sensors. | 🔴 High |
| B | **Pivot cell-click cross-filter**: `page.json` wires pivot → combo chart as `DataFilter`. Clicking a cell should filter the chart by **both site AND week**. HTML only wires row-click (site only). | 🔴 High |
| C | **Pivot excludes YR26W13**: Embedded categorical filter in pivot table explicitly excludes week `YR26W13`. That week still appears in `window.WEEKS` in current HTML. | 🔴 High |
| D | **Pivot cell colors are wrong**: PBI uses solid conditional hex backgrounds (`#73B761` Good, `#ECC846` Moderate, `#FD625E` Critical, `#000000` No Data). HTML uses low-opacity tinted cells with different colors. | 🟡 Medium |
| E | **WeekKey slicer selfFilterEnabled**: Slicer has `selfFilterEnabled: true` — it should narrow its own option list when service area / basin / site filters change. Not implemented. | 🟡 Medium |
| F | **Pivot TopN 50 on WeekKey**: Pivot has embedded TopN filter keeping only the 50 most recent weeks. If WEEKS ever exceeds 50 the pivot will diverge from HTML. | 🟢 Low |

---

## Changes Required

### 1 — gen_data.py: Fix data source paths (Priority: High)

**Problem:** gen_data.py reads two CSV files from the working directory using local filenames. Those files used to live on C22428's machine. They now live on the E: drive.

**Change:**
```python
# BEFORE (broken — reads from local dir)
dqs    = pd.read_csv("A_LONG_YRyyW_AllADSsites.csv")
detail = pd.read_csv("Detail_DQS_Components_AllADSsites.csv")

# AFTER (E: drive)
dqs    = pd.read_csv(r"E:\processed\data_quaility_checker\dqs_ads_output\A_LONG_YRyyW_AllADSsites.csv")
detail = pd.read_csv(r"E:\processed\data_quaility_checker\dqs_ads_output\Detail_DQS_Components_AllADSsites.csv")
```

**Column to verify:** The TMDL renames `data_completeness` → `uptime_10m_pct` inside the M query. The actual E: drive CSV has `data_completeness` (the rename is PBI-internal). gen_data.py already handles both names — confirm after running.

### 2 — gen_data.py: Fix parquet loading (Priority: High)

**Problem:** Parquets are loaded with a hardcoded range `for i in range(4)` using an assumed filename pattern. This will break if the file count changes.

**Change:** Use glob to discover all parquet files dynamically:
```python
import glob as _glob

meta = pd.concat([
    pd.read_parquet(f)
    for f in sorted(_glob.glob(r"E:\processed\api_vendors\ads\wwip_api_ads_site_metadata\*.parquet"))
])
ads_raw = pd.concat([
    pd.read_parquet(f)
    for f in sorted(_glob.glob(r"E:\processed\api_vendors\ads\wwip_api_ads\*.parquet"))
])
```

### 3 — index.html: Sensor chart type (Priority: High)

**Problem:** Current chart is a `Chart.js` line chart. PBI uses `lineClusteredColumnComboChart`:
- **Primary Y axis (bars):** `Sum(wwip_api_ads.level)` — sensor level readings
- **Secondary Y2 axis (lines):** `Sum(wwip_api_ads.level)` + `Sum(wwip_api_ads_site_metadata.manhole_depth)` — same readings as a line, plus manhole depth as a horizontal reference

**Change:** Convert `renderChart()` to a combo chart:
- Dataset 1: `type: 'bar'` — 4h-resampled level readings, `yAxisID: 'y'`
- Dataset 2: `type: 'line'` — same 4h-resampled level readings as a smooth line, `yAxisID: 'y2'`
- Dataset 3: `type: 'line'` — manhole depth as a flat reference line, `yAxisID: 'y2'`, dashed

The `y` and `y2` scales share the same visual range (same min/max since data is identical) — can simplify by using a single axis and just overlaying the bar + line.

### 4 — Local assets (Priority: Medium)

**Problem:** Three CDN links in `<head>`:
```html
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.2/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js"></script>
```

**Change:** Download all four files into `assets/` and update the HTML references:
```
assets/
  leaflet/leaflet.min.css
  leaflet/leaflet.min.js
  chartjs/chart.min.js
  chartjs/chartjs-plugin-datalabels.min.js
```

Download commands (run once):
```powershell
New-Item -ItemType Directory -Force "assets\leaflet","assets\chartjs"
Invoke-WebRequest "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" -OutFile "assets\leaflet\leaflet.min.css"
Invoke-WebRequest "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"  -OutFile "assets\leaflet\leaflet.min.js"
Invoke-WebRequest "https://cdn.jsdelivr.net/npm/chart.js@4.4.2/dist/chart.umd.min.js" -OutFile "assets\chartjs\chart.min.js"
Invoke-WebRequest "https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js" -OutFile "assets\chartjs\chartjs-plugin-datalabels.min.js"
```

### 5 — Title text (Priority: Low)

**Change:** Update `<h1>` and `<title>` from "ADS Data Quality Tracker" to "Data Quality Tracking for ADS Level Sensor" to match the PBI banner.

### 6 — Action buttons next to metric cards (Priority: Low / Deferred)

The 4 info-icon buttons in PBI next to the metric cards are page-navigation buttons that link to the "Report" page (`f0d02b2acbd4bca395d0`). Since the Report page is out of scope for this phase, these should be **omitted** from the HTML for now and added when the Report page is built.

---

## Execution Order

1. **Fix gen_data.py** (items 1 + 2) → regenerate `data.js` from live E: drive data
2. **Download local assets** (item 4) → update HTML `<head>` references
3. **Fix sensor chart** (item 3) → convert line → combo chart in `renderChart()`
4. **Fix title** (item 5) → 1-line change
5. Verify in browser: open `index.html` directly (no server needed), test all slicers, pivot, map, chart

---

## Data Verification After gen_data.py Rerun

After regenerating data.js, confirm:
- `window.CURRENT_WEEK` reflects a week in 2026 (not frozen at YR26W21)
- `window.DQS_ROWS` has the same or more sites than current (expected ~100+ ADS sensors)
- `window.SENSOR_READINGS` has non-empty arrays for most sites
- Metric cards show non-null values when a site is selected
- `data_completeness` column exists in the E: drive CSV (run once and check the pandas error output if it fails)
