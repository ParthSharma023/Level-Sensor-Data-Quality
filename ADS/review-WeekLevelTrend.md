# PBI → HTML Review: Week Level Trend (ADS)

**Reviewed:** 2026-06-18  
**PBI page GUID:** `90a020c8ecaf344d5bfb`  
**PBI canvas:** 1280×720  
**HTML file:** `dashboard/ADS/index.html` (tab `#pane-weekly`)

---

## Visual Inventory

| # | ID (short) | Type | x | y | w | h | Fields | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | `406089d1` | actionButton | 0 | 0 | 1280 | 80 | — | Header bar. Text reads "Data Quality Tracking for SmartCover Level Sensor" — **wrong title, copy-paste artifact in PBI source**. HTML title is correct. |
| 2 | `9d181c01` | card | 0 | 0 | 204 | 80 | Min(Last Refresh DateTime) | Overlaid on header. Equivalent is the topbar pill in HTML. |
| 3 | `3ad274c2` | card | 1117 | 0 | 163 | 80 | Count(site_id) | Embedded filter: `site_name NOT IN (null, 'WD102042Z')`. HTML removed this pill (intentional). |
| 4 | `bfca4c4d` | lineClusteredColumnComboChart | 0 | 80 | 1280 | 640 | X: WeekKey · Series: DQS_Score_Class · Y: Count(site_id) | Only column series (no Y2 line). Title hidden. Data labels ON. `drillFilterOtherVisuals: true`. |

---

## Filters Applied in PBI

| Level | Table.Column | Condition | In gen_data.py? | In HTML JS? |
|---|---|---|---|---|
| Report | wwip_api_ads_site_metadata.status | == 0 | ✅ Line 22 | N/A |
| Page | wwip_api_ads_site_metadata.site_name | Categorical (empty — no values excluded) | N/A | N/A |
| Visual (chart) | A_LONG_YRyyW_AllSCsites.WeekKey | CONTAINS 'YR25' OR CONTAINS 'YR26' | ⚠️ Implicit via `WEEKS[-50:]` | ⚠️ Implicit — weeks outside range won't appear |
| Visual (chart) | A_LONG_YRyyW_AllSCsites.WeekKey | Categorical inverted (empty) | N/A — user-interactive | N/A |
| Visual (chart) | A_LONG_YRyyW_AllSCsites.MonthYear | Categorical (empty) | N/A — user-interactive | N/A |
| Visual (chart) | wwip_api_ads_site_metadata.site_name | Categorical (empty) | N/A — user-interactive | N/A |
| Visual (count card) | A_LONG_YRyyW_AllSCsites.site_name | NOT IN (null, 'WD102042Z') | ⚠️ gen_data.py excludes 'WD102042' (no Z suffix) | N/A — pill removed |

---

## Cross-Filter Interactions

None defined on this page (`visualInteractions` is absent from `page.json`).

---

## Chart Field Audit

### PBI uses `DQS_Score_Class` — HTML uses `Class`

PBI's Series field is the **calculated column** `DQS_Score_Class`:
```
SWITCH(TRUE(),
  DQS >= 90,              "Good (≥90)",
  DQS >= 75 && DQS < 90, "Moderate (75–90)",
  DQS > 0  && DQS < 75,  "Critical (1–75)",
  ISBLANK(DQS),           "No Data (0)",
                          "No Data (0)"
)
```

HTML uses the raw `Class` column from the CSV: `"Good"`, `"Moderate"`, `"Critical"`, `"No_Data"`.

These classify the same data — the label strings differ, not the underlying grouping logic.

### Y-axis: Count(site_id), Function=2 (Count)

PBI counts rows per (WeekKey, DQS_Score_Class) — i.e. number of sensors in each class per week. The HTML stacked bar does the same via `computeWeeklyCounts()`. ✅

---

## Weeks Range Gap

| | PBI | HTML |
|---|---|---|
| Filter | WeekKey CONTAINS 'YR25' OR 'YR26' | `window.WEEKS.slice(-26)` (last 26 weeks) |
| Coverage | All YR25 + YR26 weeks in data (≈50+ weeks) | Only the 26 most recent weeks |
| `TREND_WEEKS` exported? | N/A | ❌ Not in data.js — falls back to 26-week slice |

ADS data covers from approximately YR25W01 onward. PBI shows the full YR25+YR26 history. The HTML chart shows less than half that history.

---

## Data Labels

PBI has **data labels enabled** on the bar chart (`labels.show = true`, color: ThemeDataColor 1, background transparency 100%). HTML uses `ChartDataLabels` plugin — check whether labels are actually rendering on the weekly bars, and whether they match PBI styling.

---

## Prioritized Fix List

### 🔴 Must Fix
1. **Weeks range**: Export `TREND_WEEKS` from gen_data.py as all WeekKeys that CONTAIN 'YR25' or 'YR26', and use that in `buildWeeklyChart()` instead of `WEEKS.slice(-26)`. Currently showing ~26 weeks; PBI shows ~50.

### 🟡 Should Fix
2. **DQS_Score_Class labels**: Update HTML legend labels from `"Good"/"Moderate"/"Critical"/"No_Data"` to `"Good (≥90)"/"Moderate (75–90)"/"Critical (1–75)"/"No Data (0)"` to match PBI tooltip and legend text.
3. **WD102042 vs WD102042Z**: gen_data.py excludes `'WD102042'`; PBI count card excludes `'WD102042Z'` (with Z). Verify if these are the same site or different. If different, add `'WD102042Z'` to EXCLUDE in gen_data.py.

### 🟢 Nice to Have
4. **Data label styling**: Verify `ChartDataLabels` is rendering on weekly bars and that font color matches PBI (white/light on colored bars).
5. **PBI header bug**: The actionButton in PBI says "SmartCover" on the ADS page — purely a PBI source artifact, no HTML action needed.
