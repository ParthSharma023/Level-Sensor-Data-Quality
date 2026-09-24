# ADS Dashboard Session Changes - 2026-06-16

## Scope

This session focused on the ADS static HTML dashboard in `index.html`, its generated dataset in `data.js`, and the generator script `gen_data.py`.

## Data Pipeline

- Updated `gen_data.py` to read ADS DQS and detail CSVs from the E: drive source path.
- Updated parquet loading to discover all matching parquet files dynamically with globbing instead of a fixed file count.
- Applied the report-level `status == 0` filter to exclude inactive/decommissioned sensors.
- Switched map coordinates to GIS manhole `LATITUDE` and `LONGITUDE` fields.
- Excluded `YR26W13` from both `window.WEEKS` and each row's embedded `weeks` payload.
- Kept the pivot week list capped to the 50 most recent weeks.
- Changed sensor readings resampling from 4-hour intervals to 15-minute intervals.
- Regenerated `data.js` from the E: drive source data.
- Changed `CURRENT_WEEK` logic to default to the last complete week when the latest available week is still in progress.
- Regenerated `data.js` with `window.CURRENT_WEEK = "YR26W24"` while keeping `YR26W25` selectable.

## Pivot Table

- Added Power BI-style row, column, and cell filtering from the pivot table.
- Added click-again-to-clear behavior for pivot selections.
- Added Ctrl/Cmd multi-select for pivot rows, columns, and cells.
- Made column headers clickable so WeekKey columns can filter the Sensor Readings chart.
- Made pivot cell selection filter by both site and week.
- Improved selected row, column, and cell highlighting.
- Restored the original softer tinted pivot colors after briefly switching to solid Power BI colors.
- Added map zoom-out behavior when the last pivot selection is cleared.

## Slicers And Filters

- Replaced single-select Site and Week Key dropdowns with searchable multi-select slicers.
- Replaced Meter Basin dropdown with a searchable multi-select slicer.
- Added search, select all, and clear actions to Site, Week Key, and Meter Basin slicers.
- Made Site slicer filter the visible pivot rows.
- Made Week Key slicer filter the visible pivot columns.
- Made Meter Basin slicer cascade into the Site options.
- Fixed the Meter Basin slicer popup stacking so it opens above the Current Week section and map.
- Added an explicit `Week Key` label in the top filter row.
- Kept class chips as separate multi-toggle filters.

## Sensor Readings Chart

- Converted the Sensor Readings chart to a combo chart:
  - Bar dataset for level readings.
  - Line overlay for level trend.
  - Dashed line for manhole depth on single-site views.
- Made the chart respect active pivot row, column, and cell selections.
- Made the chart respect active Site, Week Key, Meter Basin, Service Area, class, and date filters.
- Added custom start and end date inputs in the Sensor Readings section.

## Export

- Added an `Export Data` button to the Sensor Readings section.
- Export downloads a CSV of the currently filtered sensor readings.
- Export respects active dashboard filters:
  - Service Area.
  - Meter Basin.
  - Site slicer.
  - Week Key slicer.
  - Pivot row/column/cell selection.
  - Class filters.
  - Custom start/end date range.
- Exported CSV fields:
  - `Site ID`
  - `Site Name`
  - `Date/Time`
  - `Level`
- Export filename includes the selected Week Key set when applicable.

## Local Assets And Title

- Updated dashboard title text to `Data Quality Tracking for ADS Level Sensor`.
- Switched Leaflet, Chart.js, and chartjs-plugin-datalabels references from CDN links to local files under `assets/`.

## Verification Performed

- Verified `gen_data.py` compiles.
- Regenerated `data.js` successfully from the E: drive source data.
- Verified `data.js` has:
  - `window.CURRENT_WEEK = "YR26W24"`.
  - 25 visible weeks.
  - 160 sensor rows.
  - 160 sensor reading series.
  - 15-minute reading intervals.
  - No `YR26W13` payload entries.
- Verified inline dashboard JavaScript parses cleanly with the bundled Node runtime.
- Verified in browser that:
  - Dashboard loads with 160 rows and 25 Week Key columns.
  - Row, column, and cell pivot selection work.
  - Ctrl/Cmd multi-select works for pivot selections.
  - Site, Week Key, and Meter Basin searchable multi-select slicers work.
  - Week Key slicer reduces pivot columns.
  - Site slicer reduces pivot rows.
  - Meter Basin slicer opens above the Current Week section and map.
  - Dashboard shows `Current week: YR26W24`.
  - Export button and date inputs render with no console errors.

## Notes

- ADS is the implicit vendor for this dashboard page.
- The Codex in-app browser does not support completing real file downloads, so export download behavior was implemented and checked by code path and UI presence rather than by saving a file through that browser.
- `data.js` is much larger after switching readings to 15-minute intervals.

---

## Claude Code Session (same date)

### Audit & Documentation

- Ran `/pbi-sources` to document all data source paths → produced `source.md` and `source.docx`.
- Created new `/pbi-review` skill at `~/.claude/skills/pbi-review/skill.md` — audits existing PBI-to-HTML conversions against the PBIP source across all filter levels, cross-filter interactions, slicer behavior, conditional formatting, and data pipeline correctness.
- Ran `/pbi-review Detail` against the ADS PBIP → produced `review-Detail.md` (full gap report).
- Produced `implementation.md` referencing `review-Detail.md` as the authoritative gap list.
- Produced `brief-ClassFilter.md` — investigation of how the Class slicer applies at the data model level and the resulting cell-granular blanking behavior in the pivot table, with exact hex colors from `visual.json` and a comparison to current HTML behavior.

### Pivot Table — Cell Highlight

- Changed pivot data cell click from "lock chart to that week" to a **pure visual highlight**: clicking a cell puts a blue outline box around it (`outline: 2px solid #5da8ff`), with no effect on the chart or week slicer.
- Ctrl/Cmd+click toggles individual cells into a multi-selection highlight set (`selectedCells` Set keyed by `"site_name::WeekKey"`).
- Clicking an already-selected cell alone deselects it; clicking a different cell (without modifier) clears previous selection and selects the new one.
- Removed `S.chartWeek` state and the `selectSiteWeek()` function entirely; replaced with `refreshCellHighlights()`.
- Row (site name) click still selects the site and renders the chart — unchanged.

### Pivot Colors

- Reverted pivot cell background colors from solid PBI hex back to the softer opacity tints preferred by the user:
  - Good: `rgba(56,190,164,0.18)` / text `#5dd4be`
  - Moderate: `rgba(226,170,48,0.18)` / text `#e2b030`
  - Critical: `rgba(219,75,61,0.18)` / text `#f07068`
  - No Data: `rgba(120,154,184,0.08)` / text `#7c9ab8`

### Data Pipeline

- Re-ran `gen_data.py` against the live E: drive after Codex's gen_data.py fixes were already applied.
- Regenerated `data.js` with:
  - `window.CURRENT_WEEK = "YR26W25"` (overrides the YR26W24 from the Codex session — YR26W25 is the latest week present in the source data as of 2026-06-16).
  - `window.LAST_REFRESH = "2026-06-16 06:10"`.
  - 25 weeks (YR25W52 – YR26W25, excluding YR26W13).
  - 160 active sensors.
  - 142,727 total sensor reading data points (4-hour resampled — note: gen_data.py still uses 4h intervals as of this session; the 15-minute interval change listed above was a Codex change and may need reconciliation).

---

## Codex Follow-Up: Class Filter Layout Fix

### Issue Observed

- After applying Class filters such as `Moderate`, parts of the dashboard appeared to disappear or shift offscreen.
- The left side of the dashboard could look clipped, with the title starting mid-word and the filter/map column partially hidden.
- The pivot table had very bright filtered-out cells, which made non-matching cells look like missing content rather than intentionally blank Power BI-style cells.

### Root Cause

- The dashboard page itself was allowed to become wider than the viewport.
- The wide pivot matrix was contributing to page-level horizontal overflow, so the whole dashboard could appear horizontally shifted instead of only the matrix scrolling.
- The filtered-out pivot cells used a near-white background, which visually broke the dark matrix grid.

### Changes Made

- Updated `index.html` layout containment:
  - `html`, `body`, `.topbar`, `#app`, and the active tab pane are now constrained to `100%` / `100vw`.
  - Added `min-width: 0` to the main grid, right panel, pivot section, chart section, bottom grid, and metric column so CSS grid/flex children can shrink correctly.
  - Changed the main dashboard grid from `296px 1fr` to `296px minmax(0, 1fr)`.
  - Changed the bottom chart/metric grid from `1fr 158px` to `minmax(0, 1fr) 158px`.
  - Kept the pivot table itself as `width: max-content`, but contained horizontal scrolling inside `#pivot-wrap`.
- Updated Class-filter blank cell styling:
  - Replaced the bright `.piv-blank` background with subtle dark row-band backgrounds.
  - Non-matching cells now preserve the matrix structure while hiding the value text.

### Result

- The dashboard shell no longer scrolls or shifts horizontally.
- The left filter column and map stay visible.
- The pivot matrix remains horizontally scrollable inside its own pane.
- Class filters now blank non-matching cells without making the table look broken or partially erased.

### Verification

- Opened the dashboard through a local static server at `http://127.0.0.1:8766/index.html`.
- Verified rendered layout metrics in browser:
  - Document width matched viewport width: `1280 / 1280`.
  - `#app` stayed within the viewport.
  - `#left` stayed visible from `left: 0` to `right: 296`.
  - `#pivot-wrap` stayed contained inside the right panel.
  - The pivot table itself remained wider than the wrapper and used internal horizontal scrolling.
- Verified `Moderate`-only Class filter behavior:
  - 25 Week Key columns stayed visible in the matrix.
  - 4 matching sensor rows remained.
  - 96 non-matching cells were blanked inside the preserved grid.
  - Sensor count updated to `4`.
- Checked browser console errors after the change: none found.
