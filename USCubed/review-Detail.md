# PBI → HTML Review: Detail_US3_Report

**Reviewed:** 2026-06-16
**PBI page GUID:** b1138020c435adb6cb00
**PBI canvas:** 1280×720
**HTML file:** USCubed/index.html
**Data pipeline:** USCubed/generate_data.py

---

## Filters Applied in PBI

| Level | Table.Column | Condition | In gen_data.py? | In HTML JS? | Notes |
|---|---|---|---|---|---|
| Report | *(none)* | No report-level filterConfig | N/A | N/A | No status column — no filter needed ✅ |
| Page | *(none)* | No page-level filterConfig | N/A | N/A | No site exclusions ✅ |
| Visual (pivot) | dqr_us_cubed_weekly_quality.weekkey | TopN **100** most recent | ❌ `PIVOT_WEEKS = 16` | ⚠️ Uses `window.PIVOT_WEEKS` | Should be 100 — fix in gen_data.py |
| Visual (map) | dqr_us_cubed_weekly_quality.weekkey | TopN **2** most recent | N/A | ✅ Map reads `S.week` (current week only) | Functionally equivalent — map shows current week class |
| Visual (map) | Manholes.LATITUDE | NOT IN (null) | ✅ Only sites with lat/lon get plotted | ✅ `if (r.lat == null) continue` | Correct ✅ |
| Visual (# Sensors card) | dqr_us_cubed_weekly_quality.weekkey | == 'YR26W08' (hardcoded) | N/A | N/A | PBI bug — HTML dynamic count is correct ✅ |
| Visual (site slicer) | dqr_us_cubed_weekly_quality.site_name | NOT IN (null) | ✅ `'SITE-{sid}'` fallback | ✅ | Correct ✅ |

---

## Cross-Filter Interactions

| Source Visual | Target Visual | Type | Implemented? | Gap |
|---|---|---|---|---|
| pivotTable (4d635122) | comboChart (c3a72af5) | DataFilter | ⚠️ Partial | Row click selects site only — no cell click → filter chart to that specific week |

---

## Slicer Audit

| Slicer | Visual ID | Field | Mode | Sort | selfFilter | In HTML? | Gap |
|---|---|---|---|---|---|---|---|
| Service Area | 8fdb86e3 | Manholes.SERVICE_AR | Dropdown | default | true | ✅ `#f-svc` | selfFilter gap — Service Area doesn't re-narrow when Basin changes |
| Basin | b8b4e177 | Manholes.METERBASIN | Dropdown | default | true | ✅ `#f-basin` | selfFilter gap — Basin doesn't re-narrow when Service Area changes |
| Week Key | 059fc89d | dqr_us_cubed_weekly_quality.weekkey | Dropdown | **Descending** | true | ✅ `#f-week` reversed | ✅ Sort correct via `[...window.WEEKS].reverse()`; selfFilter not needed for weeks |
| Site Name | a54778d7 | dqr_us_cubed_weekly_quality.site_name | Dropdown | default | true | ✅ `#f-site` | ✅ `refreshSiteDropdown()` correctly narrows by svc + basin |

**Stale artifact:** Week slicer filterConfig in PBIP references `A_LONG_YRyyW_AllUS3sites.WeekKey` (old table, no longer in model). Safe to ignore — slicer binding is correctly on `dqr_us_cubed_weekly_quality.weekkey`.

---

## Conditional Formatting Audit (Pivot Table)

PBI uses the `Matrix_Cell_BG` DAX measure — not a simple class-column switch. Logic:

| Condition | PBI Color | HTML CSS class | HTML Color | Match? |
|---|---|---|---|---|
| `Maint_This_Week > 0` | `#6F42C1` (purple, solid) | `.piv-maint` | `rgba(111,66,193,0.22)` bg + `#c09fff` text | ❌ Opacity tint vs solid |
| DQS blank / 0 | `#000000` (black, solid) | `.piv-nd` | `rgba(120,154,184,0.08)` bg + `#7c9ab8` text | ❌ Completely wrong |
| DQS ≤ 75 (Critical) | `#E74C3C` (red, solid) | `.piv-crit` | `rgba(219,75,61,0.18)` bg + `#f07068` text | ❌ Opacity tint vs solid |
| DQS < 90 (Moderate) | `#F1C40F` (yellow, solid) | `.piv-mod` | `rgba(226,170,48,0.18)` bg + `#e2b030` text | ❌ Opacity tint vs solid |
| DQS ≤ 100 (Good) | `#2ECC71` (green, solid) | `.piv-good` | `rgba(56,190,164,0.18)` bg + `#5dd4be` text | ❌ Opacity tint vs solid |

**Fix:** Change CSS classes to solid backgrounds with white text:
- `.piv-maint { background:#6F42C1; color:#fff; }`
- `.piv-crit  { background:#E74C3C; color:#fff; }`
- `.piv-mod   { background:#F1C40F; color:#1a1a1a; }` (dark text on yellow)
- `.piv-good  { background:#2ECC71; color:#fff; }`
- `.piv-nd    { background:#000000; color:rgba(255,255,255,0.5); }`

---

## Visual Inventory vs HTML

Sorted top-to-bottom, left-to-right:

| # | ID (short) | PBI Type | Fields / Label | In HTML? | Gap |
|---|---|---|---|---|---|
| 1 | 39536e76 | actionButton/title | "Data Quality Tracking for USCubed Level Sensor" | ⚠️ | `<h1>` says "USCubed Data Quality Tracker" — text differs |
| 2 | 8fdb86e3 | slicer (Dropdown) | Manholes.SERVICE_AR | ✅ `#f-svc` | selfFilter gap (minor) |
| 3 | b8b4e177 | slicer (Dropdown) | Manholes.METERBASIN | ✅ `#f-basin` | selfFilter gap (minor) |
| 4 | 059fc89d | slicer (Dropdown) | weekkey, Descending | ✅ `#f-week` | ✅ |
| 5 | a54778d7 | slicer (Dropdown) | site_name | ✅ `#f-site` | ✅ |
| 6 | 2e61ad3e | card | CountNonNull(site_id) "# Sensors" — hardcoded YR26W08 | ✅ `#sensor-count` | HTML dynamic is better ✅ |
| 7 | 9d698d8e | Custom map (Mapbox) | Manholes.LAT/LON, Min(class) | ✅ Leaflet substitute | Maintenance color ✅, class color ✅ |
| 8 | 4d635122 | pivotTable | site_name × weekkey, Avg(dqs), Matrix_Cell_BG | ⚠️ | Colors are opacity tints not solid; TopN 100 not applied |
| 9 | 55c44232 | card | Avg(data_completeness) | ✅ `#mc-comp` | ✅ |
| 10 | b7a474cd | actionButton (info) | PageNavigation → 'Definition' (tooltip, hidden) | ❌ | Deferred — tooltip page not in scope |
| 11 | 8de06456 | card | Avg(data_downtime) | ✅ `#mc-down` | ✅ |
| 12 | d49b8ab9 | actionButton (info) | PageNavigation → 'Definition' | ❌ | Deferred |
| 13 | 2069f870 | card | Avg(spike_pct) | ✅ `#mc-spike` | ✅ |
| 14 | b0b469d5 | actionButton (info) | PageNavigation → 'Definition' | ❌ | Deferred |
| 15 | 38ecdd4b | card | Avg(flatline_pct) | ✅ `#mc-flat` | ✅ |
| 16 | 7ba08091 | actionButton (info) | PageNavigation → 'Definition' | ❌ | Deferred |
| 17 | c3a72af5 | lineClusteredColumnComboChart | datetime (x), Avg(level) bars Y1, Max(manhole_depth) line Y2 | ⚠️ | Chart is line-only (`type:'line'`); PBI uses bars for readings + secondary-axis line for depth |

---

## Data Pipeline Audit (generate_data.py)

| Check | Status | Detail |
|---|---|---|
| Source paths match source.md | ✅ | All 5 parquet paths correct; Manholes CSV path correct |
| Report-level filter | ✅ N/A | No status column |
| Page-level site exclusion | ✅ N/A | No exclusions |
| **PIVOT_WEEKS count** | ❌ | `PIVOT_WEEKS = 16` — PBI pivot TopN is **100**. Should be 100. |
| **CURRENT_WEEK last-complete-week** | ❌ | `current_week = all_weeks[-1]` — no partial-week guard |
| **Manholes lat/lon** | ❌ | `usecols=['MH_NUMBER','SERVICE_AR','METERBASIN']` — missing LONGITUDE, LATITUDE. Uses API metadata lat/lon which may diverge from GIS source. |
| **Site name normalization** | ❌ | Raw site_name used as-is. Must strip `-[digits]` suffix, collapse variants, uppercase. |
| Device ID in output | ✅ N/A | device_id not exposed in DQS_ROWS output — not shown in HTML. No change needed here. |
| Maintenance set | ✅ | `maint_set` built from `dqr_us_cubed_maintenance_schedule` |
| Maint flag in week entry | ✅ | `'maint': (str(sid), wk) in maint_set` — correct |
| Parquet discovery | ✅ | glob-based — correct |
| data.js staleness | ⚠️ | Check `data-core.js` header for generation date |

---

## HTML Audit — What's Already Correct

The existing `index.html` is well-built. These things do NOT need changing:
- Maintenance purple in pivot: `wd.maint ? 'piv-maint'` ✅
- Maintenance purple on map: `wd.maint ? '#6f42c1'` ✅
- Map legend includes Maintenance dot ✅
- All 4 metric cards wired correctly ✅
- Service area / basin narrows site dropdown via `refreshSiteDropdown()` ✅
- Week slicer reversed (most recent first) ✅
- Class chip filters wired ✅
- Weekly + Monthly trend tabs ✅
- Sensor readings via `window.SENSOR_READINGS[siteName]` ✅

---

## Prioritized Fix List

### 🔴 Must Fix (data correctness)

1. **generate_data.py: `PIVOT_WEEKS = 100`** (currently 16)
2. **generate_data.py: Site name normalization** — strip `-[digits]` suffix, uppercase, collapse variants across all tables (wq, diag, maint, reads)
3. **generate_data.py: Last-complete-week guard** on `CURRENT_WEEK`
4. **generate_data.py: Manholes lat/lon** — add `LONGITUDE`, `LATITUDE` to `usecols`; prefer GIS coords over API metadata lat/lon

### 🟡 Should Fix (visual fidelity)

5. **index.html: Pivot cell colors** — replace opacity tints with PBI solid colors (see table above); white text on colored backgrounds
6. **index.html: Sensor chart type** — change from `type:'line'` to Chart.js mixed type: bars for level readings (Y1), dashed line for manhole_depth (Y2 / secondary axis)
7. **index.html: Title** — change `<h1>` from "USCubed Data Quality Tracker" to "Data Quality Tracking for USCubed Level Sensor"
8. **index.html: datalabels on sensor chart** — add `plugins: { datalabels: { display: false } }` to sensor chart options (plugin auto-registers globally)

### 🟢 Nice to Have

9. **index.html: Local assets** — copy Leaflet, Chart.js, datalabels from CDN to `assets/` folder (offline use)
10. **generate_data.py: Per-sensor readings files** — align to SmartCover lazy-load pattern (`readings/{site_id}.js`) instead of year-split
11. **index.html: renderChart guard** — when no site selected, show "Select a sensor" instead of aggregating all sensors (prevents freeze on load)

---

## PBI Inconsistencies — Do NOT Replicate

| Issue | PBI behavior | HTML behavior | Verdict |
|---|---|---|---|
| # Sensors card hardcoded `weekkey = 'YR26W08'` | Always stale count | Dynamic by `S.week` | ✅ HTML correct |
| Site slicer default selection `'SW077082x'` baked in | Stale session state | No default selection | ✅ HTML correct |
