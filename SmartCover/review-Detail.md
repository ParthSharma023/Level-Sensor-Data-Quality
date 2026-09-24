# PBI → HTML Review: Detail

**Reviewed:** 2026-06-16  
**PBI canvas:** 1280×720  
**HTML file:** index.html  
**PBIP page GUID:** f9444d1160dd00b75b89  

---

## Filters Applied in PBI

| Level | Table.Column | Condition | In gen_data.py? | In HTML JS? | Notes |
|---|---|---|---|---|---|
| Report | *(none)* | *(no report-level filterConfig)* | N/A | N/A | SmartCover has no `status` column — no filter needed ✅ |
| Page | *(none)* | *(no page-level filterConfig)* | N/A | N/A | No site exclusions unlike ADS ✅ |
| Visual (pivot) | A_LONG_YRyyW_AllSCsites.WeekKey | NOT IN ('YR26W02') | ✅ `PIVOT_WEEKS` | ✅ `window.PIVOT_WEEKS` | Correctly excluded from pivot only; still in `WEEKS` slicer |
| Visual (pivot) | A_LONG_YRyyW_AllSCsites.WeekKey | TopN 50 (most recent by Max WeekKey) | ✅ `WEEKS[-50:]` | N/A | Correct |
| Visual (combo) | *(none)* | *(no data_type filter)* | N/A | N/A | SmartCover readings have no `data_type` column — no filter needed ✅ |
| Visual (# Good card) | A_LONG_YRyyW.Class + WeekKey | Class='Good', WeekKey='YR26W18' hardcoded | N/A | N/A | PBI bug — do NOT replicate |
| Visual (# Critical card) | A_LONG_YRyyW.Class + WeekKey | Class='Critical', WeekKey='YR26W09' hardcoded | N/A | N/A | PBI bug — do NOT replicate |
| Visual (# No Data card) | A_LONG_YRyyW.Class + WeekKey | Class='No_Data', WeekKey='YR26W09' hardcoded | N/A | N/A | PBI bug — do NOT replicate |

---

## Cross-Filter Interactions

| Source Visual | Target Visual | Type | Implemented in HTML? | Gap |
|---|---|---|---|---|
| pivotTable (5a3ad6f8) | comboChart (2f3c0043) | DataFilter | ⚠️ Partial | Row click selects site only. Cell click should also filter chart to that specific week's readings. |

---

## Slicer Audit

| Slicer | Visual ID | Field | Mode | Sort | selfFilter | syncGroup | HTML | Gap |
|---|---|---|---|---|---|---|---|---|
| Class | 04ddcabf | A_LONG_YRyyW.Class | Dropdown | default | false | Class | Chip buttons | ⚠️ Visual difference; functionally equivalent. Chips are better UX. |
| WeekKey | 6c4282522 | A_LONG_YRyyW.WeekKey | Dropdown | **Descending** | **true** | WeekKey | `<select>` reversed | ⚠️ selfFilter not wired — options should narrow when other filters change |
| SERVICE_AR | aead491a | Manholes.SERVICE_AR | Dropdown | default | false | none | `<select>` | ✅ |
| METERBASIN | *(unread)* | Manholes.METERBASIN | Dropdown | default | likely true | none | `<select>` | ⚠️ Likely same selfFilter gap as ADS |
| site_name | *(unread)* | Detail_DQS_Components.site_name | Dropdown | default | likely true | none | `<select>` | ✅ `refreshSiteDropdown()` re-filters on svc/basin change |

---

## Conditional Formatting Audit (Pivot Table)

| Class | PBI Background (solid) | HTML Background (tint) | PBI Text | HTML Text | Match? |
|---|---|---|---|---|---|
| Good | `#73B761` | `rgba(56,190,164,0.18)` | default white | `#5dd4be` | ❌ Wrong color + opacity |
| Moderate | `#ECC846` | `rgba(226,170,48,0.18)` | default white | `#e2b030` | ❌ Wrong color + opacity |
| Critical | `#FD625E` | `rgba(219,75,61,0.18)` | default white | `#f07068` | ❌ Wrong color + opacity |
| No Data | `#000000` (solid black) | `rgba(120,154,184,0.08)` (near-transparent) | default white | `#7c9ab8` | ❌ Completely wrong |

Subtotals: disabled in PBI (`rowSubtotals/columnSubtotals: false`). HTML has none. ✅  
Row/column headers: bold in PBI. HTML has `font-weight:700` on `#piv th`. ✅

---

## Visual Inventory vs HTML

| # | PBI ID (short) | PBI Type | Fields / Label | In HTML? | Gap |
|---|---|---|---|---|---|
| 1 | 96812c20 | actionButton | Title banner — "Data Quality Tracking for SmartCover Level Sensor" | ⚠️ | `<h1>` says "SmartCover Data Quality Tracker" — text differs |
| 2 | *(unread)* | card | Last Refresh DateTime | ✅ | `window.LAST_REFRESH` in topbar-sub |
| 3 | aead491a | slicer (Dropdown) | Manholes.SERVICE_AR | ✅ | Correct |
| 4 | *(unread)* | slicer (Dropdown) | Manholes.METERBASIN | ✅ | selfFilter gap |
| 5 | 131f0cf9 | card | `Min(Detail_DQS_Components.site_id)` = total sensor count | ✅ | `#sensor-count` dynamic count — correct |
| 6 | *(unread)* | slicer (Dropdown) | Detail_DQS_Components.site_name | ✅ | Correct |
| 7 | 04ddcabf | slicer (Dropdown/syncGroup=Class) | A_LONG_YRyyW.Class | ⚠️ | Chip buttons — functionally OK |
| 8 | 6c4282522 | slicer (Dropdown/syncGroup=WeekKey) | A_LONG_YRyyW.WeekKey | ✅ | selfFilter gap only |
| 9 | a75d04c0 | textbox | "Current Week:" | ❌ | Not in HTML — current week only shown in pill |
| 10 | 5c9a55ea | card | # Good (hardcoded YR26W18, Class='Good') | ⚠️ | HTML `kpi-good` is dynamic by `S.week` — better than PBI |
| 11 | *(unread)* | card | # Moderate | ⚠️ | Same — HTML dynamic approach is better |
| 12 | b56cdc38 | card | # Critical (hardcoded YR26W09, Class='Critical') | ⚠️ | Same |
| 13 | 7df264eb | card | # No Data (hardcoded YR26W09, Class='No_Data') | ⚠️ | Same |
| 14 | 5a3ad6f8 | pivotTable | site_name × WeekKey, Avg(DQS) | ⚠️ | 3 gaps: wrong colors, cell-click, YR26W02 not in visual |
| 15 | *(unread)* | Custom map (PBI_CV) | Manholes.LAT/LON, WeekClass color | ⚠️ | HTML uses metadata lat/lon — wrong coordinate source |
| 16 | *(unread)* | card | Sum(uptime_10m_pct) = "% Data Completeness" | ✅ | `mc-comp` |
| 17 | 2f3c0043 | lineClusteredColumnComboChart | datetime, level (bars + line), manhole_depth (line) | ❌ | HTML uses line-only; PBI is combo (bars + secondary-axis lines) |
| 18–21 | *(unread)* | actionButton ×4 | Info icon → PageNavigation | ⚠️ | Not in HTML — deferred until Report page built |
| 22 | 005352fb | card | Sum(flatline_pct) | ✅ | `mc-flat` |
| 23 | 4816f4fb | card | Sum(spike_pct) | ✅ | `mc-spike` |
| 24 | *(unread)* | card | Sum(data_downtime) | ✅ | `mc-down` |

---

## SmartCover-Specific Differences vs ADS

These are differences in the PBIP source itself — do **not** assume ADS behavior applies here:

| Item | ADS | SmartCover |
|---|---|---|
| Report-level status filter | `status == 0` on site_metadata | **None** — no status column |
| Page-level site exclusion | `NOT IN (null, 'WD102042')` | **None** |
| Pivot excluded week | `YR26W13` | **`YR26W02`** |
| # Good hardcoded week | `YR26W20` | **`YR26W18`** |
| # Critical/No Data hardcoded week | `YR26W20` | **`YR26W09`** |
| Combo chart data_type filter | `data_type == 'LRDEPTH'` | **None** (column doesn't exist) |
| Map coordinate source | Manholes.LONGITUDE/LATITUDE | Same — but gen_data.py loads without these columns |

---

## Map Coordinate Source Discrepancy

PBI map visual binds to `Manholes.LONGITUDE` and `Manholes.LATITUDE` (GIS database). HTML gen_data.py loads Manholes.csv with only `["MH_NUMBER", "SERVICE_AR", "METERBASIN"]` — then falls back to `m_row.get("latitude")` from API metadata. The GIS source is authoritative; the API metadata coordinates may diverge for newer or corrected sites.

**Fix:** add `"LONGITUDE", "LATITUDE"` to Manholes `usecols`, build `mh_idx` with those columns, and in the DQS_ROWS loop prefer `mh_row['LATITUDE']`/`mh_row['LONGITUDE']` over `m_row.get("latitude")`/`m_row.get("longitude")`.

---

## Data Pipeline Audit (gen_data.py)

| Check | Status | Detail |
|---|---|---|
| CSV paths match source.md | ✅ | `dqs_smartcover_output\A_LONG_YRyyW_AllSCsites.csv` and `Detail_DQS_Components_AllSCsites.csv` correct |
| Parquet discovery (glob) | ✅ | Uses `META_DIR.glob("*.parquet")` and `READINGS_DIR.glob("*.parquet")` |
| Report-level filter | ✅ N/A | No status column in SmartCover metadata |
| Page-level site exclusion | ✅ N/A | No exclusions in PBIP |
| Pivot week exclusion (YR26W02) | ✅ | `PIVOT_WEEKS` excludes it; `WEEKS` keeps it (correct — slicer should still show it) |
| TopN 50 cap | ✅ | `WEEKS[-50:]` in PIVOT_WEEKS |
| CURRENT_WEEK last-complete-week logic | ❌ | `CURRENT_WEEK = WEEKS[-1]` — no check for in-progress week. Should use `WEEKS[-2]` when `WEEKS[-1]` == current partial week (match ADS logic) |
| Map coordinates (GIS source) | ❌ | Uses `m_row.get("latitude"/"longitude")` from API metadata. Must load `LONGITUDE`/`LATITUDE` from Manholes.csv instead |
| data.js staleness | ⚠️ | Check data.js header comment for generation date vs today (2026-06-16) |

---

## ADS Session-Changes Features Not Yet in SmartCover HTML

The following features were built for ADS and need to be ported to SmartCover. They are listed in order of impact:

### 🔴 Must Port — Interactions & Data Correctness

1. **gen_data.py: CURRENT_WEEK last-complete-week check** — `if WEEKS[-1] == latest_partial_week: CURRENT_WEEK = WEEKS[-2]`
2. **gen_data.py: Map coordinates from Manholes** — add `LONGITUDE`, `LATITUDE` to `usecols`; prefer GIS coords in DQS_ROWS loop
3. **index.html: Pivot cell click → pure visual highlight** — clicking a cell should put a blue outline on it (`outline: 2px solid #5da8ff`) with no effect on chart or week slicer. Ctrl/Cmd+click for multi-cell highlight. Row click still selects site and renders chart (unchanged).
4. **index.html: Layout containment** — `#app` grid: `296px minmax(0, 1fr)`; `#bottom` grid: `minmax(0, 1fr) 158px`; add `min-width: 0` to `#app`, `#right`, `#pivot-section`, `#chart-section`, `#bottom`, `#metric-cards`; constrain `html`, `body`, `.topbar`, `#app`, `.tab-pane.active` to `100%`/`100vw`.
5. **index.html: Class filter blank cell styling** — filtered-out pivot cells should use subtle dark row-band background (not bright white/near-white), preserving matrix structure.

### 🔴 Must Port — Missing Features

6. **index.html: Multi-select searchable slicers** for Site, Week Key, and Meter Basin (replace `<select>` with popup multi-select panels with search, Select All, and Clear).
7. **index.html: Ctrl/Cmd multi-select on pivot rows and columns**
8. **index.html: Pivot column header click** → filters Sensor Readings chart to that week's data
9. **index.html: Export Data button** — CSV download of filtered sensor readings (Site ID, Site Name, Date/Time, Level); respects all active filters

### 🟡 Should Port — Visual Fidelity

10. **index.html: Pivot cell colors** → replace opacity tints with PBI solid colors: Good `#73B761`, Moderate `#ECC846`, Critical `#FD625E`, No Data `#000000` (black bg, white text)
11. **index.html: Sensor chart type** → combo: clustered bar for level readings, line overlay for level trend, dashed line for manhole depth
12. **index.html: Local assets** → move Leaflet, Chart.js, chartjs-plugin-datalabels from CDN to `assets/` folder

### 🟢 Nice to Have

13. **index.html: Dashboard title** → "Data Quality Tracking for SmartCover Level Sensor"
14. **index.html: "Current Week:" textbox label** → add label above KPI count cards
15. **index.html: METERBASIN selfFilter** → narrow basin options when service area changes
16. **index.html: Map zoom-out** when last pivot selection is cleared
17. **index.html: Meter Basin slicer popup stacking** → opens above Current Week section and map

---

## PBI Inconsistencies — Do NOT Replicate

| Issue | PBI behavior | HTML behavior | Verdict |
|---|---|---|---|
| KPI cards # Good/Critical/No Data hardcoded weeks | Always show counts for stale weeks (YR26W18 or YR26W09) | Dynamic — updates with `S.week` | ✅ HTML is correct |
| KPI cards use different class fields per card | # Good uses `DQS_Score_Class`; others use `Class` | All cards use same `S.week` logic | ✅ HTML is consistent |
