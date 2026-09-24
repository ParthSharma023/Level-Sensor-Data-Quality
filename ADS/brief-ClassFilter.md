# Brief: Class Filter — PBI Behavior & Visual Specification

## Source Visual

`04ddcabf5b98e320b4e1` — `slicer`, Dropdown mode  
Field: `A_LONG_YRyyW_AllSCsites.Class`  
Position: x=0, y=83 (top-left of filter area, first slicer)  
`drillFilterOtherVisuals: true` | `syncGroup: "Class"` (field + filter synced across pages)  
No `selfFilterEnabled` — the dropdown list does not narrow when other slicers change.

---

## How It Works at the Data Model Level

The Class slicer applies a cross-filter directly on the `A_LONG_YRyyW_AllSCsites` table. Every row in that table is a `(site_name, WeekKey)` pair with its own `Class` value ("Good", "Moderate", "Critical", "No_Data"). When you select a class, PBI removes all rows from that table that don't match, before any visual renders.

---

## Pivot Table Visual Behavior (the important part)

This is where the HTML and PBI diverge significantly.

**PBI pivot when Class = "Good" selected:**

| Dimension | What happens |
|---|---|
| **Row (site)** | A site ROW appears only if it has ≥1 matching-class week among the displayed columns. If a site has zero Good weeks, the row vanishes entirely. |
| **Column (WeekKey)** | Fixed by the embedded TopN-50 / exclude-YR26W13 filter. Week columns do NOT disappear based on the class filter — they're determined independently. |
| **Cell** | A cell shows its DQS value + background color **only if that specific (site × week) combo matches the selected Class**. Non-matching cells become **blank white** — no value, no color. |
| **Color** | Conditional formatting still applies exactly on visible cells: `#73B761` Good, `#ECC846` Moderate, `#FD625E` Critical, `#000000` No_Data. The color is evaluated per-cell using `FirstNonNull(Class)` on the filtered data. |

**Visual effect of selecting "Good":**
- A site row with mostly-green history shows only its green cells; all other weeks for that row go blank
- A site whose current week is Good but had Critical weeks — those Critical cells become blank; only the Good cells remain
- A site with no Good weeks at all: entire row disappears

**Multi-class selection** (e.g., Good + Moderate):
- Cells matching either class show their color (green or yellow)
- Critical and No_Data cells within those rows go blank
- Sites with no Good or Moderate weeks disappear

---

## Conditional Formatting (exact spec from visual.json)

The background color rule is applied to the `Sum(DQS)` values well, using `Function: 3` (FirstNonNull) on the Class column — so each cell's color is driven by the Class value of that specific (site × week) row.

| Class value | Background hex | Notes |
|---|---|---|
| `No_Data` | `#000000` | Evaluated first (highest priority in the Cases list) |
| `Good` | `#73B761` | |
| `Moderate` | `#ECC846` | |
| `Critical` | `#FD625E` | |
| *(blank cell)* | *(no rule applies)* | Default white/transparent — no background |

No rule is defined for unmatched/blank cells, so they render with whatever the default table cell background is (white in PBI's theme).

Column headers and row headers are **bold** (both `columnHeaders` and `rowHeaders` explicitly set `bold: true`). No subtotals (both `rowSubtotals` and `columnSubtotals: false`).

---

## KPI Count Cards — Class Field Inconsistency

This is a confirmed bug in PBI, documented here for completeness:

| Card | Visual ID | Field | Hardcoded WeekKey | Class column used |
|---|---|---|---|---|
| # Good | 5c9a55ea | `A_LONG_YRyyW.DQS_Score_Class == 'Good (≥90)'` | `YR26W20` | `DQS_Score_Class` (different field) |
| # Moderate | c4a111b4 | `Detail_DQS_Components.WeekClass == 'Moderate'` | `YR26W20` | `WeekClass` (different table) |
| # No Data | 7df264eb | `Detail_DQS_Components.WeekClass == 'No_Data'` | `YR26W20` | `WeekClass` (different table) |

The # Good card uses `DQS_Score_Class` from `A_LONG_YRyyW` with labels like `"Good (≥90)"`, while the other three cards use `WeekClass` from `Detail_DQS_Components` with labels like `"Moderate"`. All four are hardcoded to `YR26W20`. These cards partially respond to the Class slicer but produce unreliable numbers because the class fields and week filters are inconsistent across the four. **HTML's dynamic approach (counting classes from S.week across current rows) is correct — don't replicate this.**

---

## HTML Gap Summary

| Behavior | PBI | HTML (current) |
|---|---|---|
| Class chip / slicer triggers... | **Cell-level blanking** — non-matching cells become blank within still-visible rows | **Row-level hiding** — entire site rows are hidden if `current_class` doesn't match |
| Site appears if... | It has any matching-class week in the displayed columns | Its `current_class` (latest week) matches |
| Non-matching cells within a displayed row | Go blank (white, no value) | Still show their color and value |
| Multi-class selection | Mix of colors visible; non-selected cells blank | All selected-class rows fully visible |

The PBI behavior is **cell-granular** — the Class filter is essentially a WHERE clause on the underlying (site × week) table, not a row-header filter. The HTML currently treats it as a row-visibility filter, which is a fundamentally different visual effect. Whether to close this gap is a design decision — the HTML's row-level approach is actually more legible in some ways (you see full histories for matching sites), but it doesn't faithfully replicate PBI's behavior.
