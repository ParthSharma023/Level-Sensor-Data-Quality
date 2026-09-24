

======================================================================
00. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
/* abbreviate week key: YR25W52 → 25W52 */
function abbr(wk) { return wk.replace('YR',''); }

/* ── state ─────────────────────────────────────────────────────────── */
const S = {
  svc:     '',
  week:      window.CURRENT_WEEK,
--- NEW ---
/* abbreviate week key: YR25W52 → 25W52 */
function abbr(wk) { return wk.replace('YR',''); }

/* last completed ISO week relative to today's date, formatted as YRxxWyy */
function lastCompletedWeek() {
  const d = new Date();
  d.setDate(d.getDate() - 7);
  const tmp = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = tmp.getUTCDay() || 7;
  tmp.setUTCDate(tmp.getUTCDate() + 4 - day);
  const yearStart = new Date(Date.UTC(tmp.getUTCFullYear(), 0, 1));
  const week = Math.ceil(((tmp - yearStart) / 86400000 + 1) / 7);
  const key = `YR${String(tmp.getUTCFullYear()).slice(-2)}W${String(week).padStart(2,'0')}`;
  return window.WEEKS.includes(key) ? key : window.WEEKS[window.WEEKS.length - 1];
}

/* ── state ─────────────────────────────────────────────────────────── */
const S = {
  svc:     '',
  week:      lastCompletedWeek(),


======================================================================
01. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  S.svc = ''; S.week = window.CURRENT_WEEK;
--- NEW ---
  S.svc = ''; S.week = lastCompletedWeek();


======================================================================
02. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  document.getElementById('week-pill').textContent  = 'Current week: ' + window.CURRENT_WEEK;
--- NEW ---
  document.getElementById('week-pill').textContent  = 'Last Refresh: ' + window.LAST_REFRESH;


======================================================================
03. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
function abbr(wk) { return wk.replace('YR',''); }

/* ── state ─────────────────────────────────────────────────────────── */
const S = {
  svc:          '',
  week:         window.CURRENT_WEEK,
--- NEW ---
function abbr(wk) { return wk.replace('YR',''); }

/* last completed ISO week relative to today's date, formatted as YRxxWyy */
function lastCompletedWeek() {
  const d = new Date();
  d.setDate(d.getDate() - 7);
  const tmp = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = tmp.getUTCDay() || 7;
  tmp.setUTCDate(tmp.getUTCDate() + 4 - day);
  const yearStart = new Date(Date.UTC(tmp.getUTCFullYear(), 0, 1));
  const week = Math.ceil(((tmp - yearStart) / 86400000 + 1) / 7);
  const key = `YR${String(tmp.getUTCFullYear()).slice(-2)}W${String(week).padStart(2,'0')}`;
  return window.WEEKS.includes(key) ? key : window.WEEKS[window.WEEKS.length - 1];
}

/* ── state ─────────────────────────────────────────────────────────── */
const S = {
  svc:          '',
  week:         lastCompletedWeek(),


======================================================================
04. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
  S.svc = ''; S.week = window.CURRENT_WEEK;
--- NEW ---
  S.svc = ''; S.week = lastCompletedWeek();


======================================================================
05. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
  document.getElementById('week-pill').textContent = 'Current week: ' + window.CURRENT_WEEK;
--- NEW ---
  document.getElementById('week-pill').textContent = 'Last Refresh: ' + window.LAST_REFRESH;


======================================================================
06. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
function abbr(wk) { return wk.replace('YR', ''); }

/* ── state ─────────────────────────────────────────────────────────── */
const S = {
  svc:          '',
  week:         window.CURRENT_WEEK,
--- NEW ---
function abbr(wk) { return wk.replace('YR', ''); }

/* last completed ISO week relative to today's date, formatted as YRxxWyy */
function lastCompletedWeek() {
  const d = new Date();
  d.setDate(d.getDate() - 7);
  const tmp = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = tmp.getUTCDay() || 7;
  tmp.setUTCDate(tmp.getUTCDate() + 4 - day);
  const yearStart = new Date(Date.UTC(tmp.getUTCFullYear(), 0, 1));
  const week = Math.ceil(((tmp - yearStart) / 86400000 + 1) / 7);
  const key = `YR${String(tmp.getUTCFullYear()).slice(-2)}W${String(week).padStart(2,'0')}`;
  return window.WEEKS.includes(key) ? key : window.WEEKS[window.WEEKS.length - 1];
}

/* ── state ─────────────────────────────────────────────────────────── */
const S = {
  svc:          '',
  week:         lastCompletedWeek(),


======================================================================
07. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
  S.svc = ''; S.week = window.CURRENT_WEEK;
--- NEW ---
  S.svc = ''; S.week = lastCompletedWeek();


======================================================================
08. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
  document.getElementById('week-pill').textContent = 'Current week: ' + window.CURRENT_WEEK;
--- NEW ---
  document.getElementById('week-pill').textContent = 'Last Refresh: ' + window.LAST_REFRESH;


======================================================================
09. Edit -> dashboard\ADS\styles.css
======================================================================
--- OLD ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar h1 {
--- NEW ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
  background: rgba(122, 156, 199, 0.1);
  border: 1px solid rgba(122, 156, 199, 0.25);
  color: var(--text);
  text-decoration: none;
  font-size: 18px;
  transition: background 0.15s;
}
.back-btn:hover {
  background: rgba(122, 156, 199, 0.22);
}

.topbar h1 {


======================================================================
10. Edit -> dashboard\SmartCover\styles.css
======================================================================
--- OLD ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar h1 {
--- NEW ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
  background: rgba(122, 156, 199, 0.1);
  border: 1px solid rgba(122, 156, 199, 0.25);
  color: var(--text);
  text-decoration: none;
  font-size: 18px;
  transition: background 0.15s;
}
.back-btn:hover {
  background: rgba(122, 156, 199, 0.22);
}

.topbar h1 {


======================================================================
11. Edit -> dashboard\SmartCover\styles.css
======================================================================
--- OLD ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar h1 {
--- NEW ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
  background: rgba(122, 156, 199, 0.1);
  border: 1px solid rgba(122, 156, 199, 0.25);
  color: var(--text);
  text-decoration: none;
  font-size: 18px;
  transition: background 0.15s;
}
.back-btn:hover {
  background: rgba(122, 156, 199, 0.22);
}

.topbar h1 {


======================================================================
12. Edit -> dashboard\USCubed\styles.css
======================================================================
--- OLD ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar h1 {
--- NEW ---
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 26px 18px;
  border-bottom: 1px solid rgba(122, 156, 199, 0.12);
}

.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
  background: rgba(122, 156, 199, 0.1);
  border: 1px solid rgba(122, 156, 199, 0.25);
  color: var(--text);
  text-decoration: none;
  font-size: 18px;
  transition: background 0.15s;
}
.back-btn:hover {
  background: rgba(122, 156, 199, 0.22);
}

.topbar h1 {


======================================================================
13. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
<header class="topbar">
  <div>
    <h1>Data Quality Tracking for ADS Level Sensor</h1>
    <p id="topbar-sub" class="muted">—</p>
  </div>
--- NEW ---
<header class="topbar">
  <div class="topbar-brand">
    <a href="../index.html" class="back-btn" title="Back to Overview">&#8592;</a>
    <div>
      <h1>Data Quality Tracker: ADS</h1>
      <p id="topbar-sub" class="muted">—</p>
    </div>
  </div>


======================================================================
14. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
<header class="topbar">
  <div>
    <h1>Data Quality Tracking for SmartCover Level Sensor</h1>
    <p id="topbar-sub" class="muted">—</p>
  </div>
--- NEW ---
<header class="topbar">
  <div class="topbar-brand">
    <a href="../index.html" class="back-btn" title="Back to Overview">&#8592;</a>
    <div>
      <h1>Data Quality Tracker: SmartCover</h1>
      <p id="topbar-sub" class="muted">—</p>
    </div>
  </div>


======================================================================
15. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
<header class="topbar">
  <div>
    <h1>Data Quality Tracking for USCubed Level Sensor</h1>
    <p id="topbar-sub" class="muted">—</p>
  </div>
--- NEW ---
<header class="topbar">
  <div class="topbar-brand">
    <a href="../index.html" class="back-btn" title="Back to Overview">&#8592;</a>
    <div>
      <h1>Data Quality Tracker: USCubed</h1>
      <p id="topbar-sub" class="muted">—</p>
    </div>
  </div>


======================================================================
16. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    `Houston Wastewater · Acoustic Doppler Sensors · Last refresh: ${window.LAST_REFRESH}`;
--- NEW ---
    `Houston Wastewater · Acoustic Doppler Sensors`;


======================================================================
17. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
    `Houston Wastewater · SmartCover Sensors · Last refresh: ${window.LAST_REFRESH}`;
--- NEW ---
    `Houston Wastewater · SmartCover Sensors`;


======================================================================
18. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
    `Houston Wastewater · USCubed Sensors · Last refresh: ${window.LAST_REFRESH}`;
--- NEW ---
    `Houston Wastewater · USCubed Sensors`;


======================================================================
19. Edit -> dashboard\ADS\styles.css
======================================================================
--- OLD ---
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
--- NEW ---
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-shrink: 0;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 8px;


======================================================================
20. Edit -> dashboard\SmartCover\styles.css
======================================================================
--- OLD ---
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
--- NEW ---
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-shrink: 0;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 8px;


======================================================================
21. Edit -> dashboard\USCubed\styles.css
======================================================================
--- OLD ---
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
--- NEW ---
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-shrink: 0;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 8px;


======================================================================
22. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
    .topbar > div:first-child { flex: 0 0 220px; min-width: 0; }
    .topbar h1 { font-size: 16px; line-height: 1.3; white-space: normal; }
    .topbar p  { font-size: 12px; margin-top: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
--- NEW ---
    .topbar > div { min-width: 0; }
    .topbar h1 { font-size: 24px; }
    .topbar p  { font-size: 13px; margin-top: 3px; }
    .topbar h1, .topbar p { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }


======================================================================
23. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    /* ── aggregate all filtered rows ── */
    const activeRows = rows || currentRows();
    if (!activeRows.length) { _showEmpty('No sensors match current filters'); return; }

    /* sum levels by timestamp bucket across all sites */
--- NEW ---
    /* ── aggregate all filtered rows ── */
    const activeRows = rows || currentRows();
    if (!activeRows.length) { _showEmpty('No sensors match current filters'); return; }

    const _depthSites = cellPairs && cellPairs.length ? cellPairs.map(p => BY_SITE[p.site]) : activeRows;
    const _depthVals  = _depthSites.map(r => r?.manhole_depth).filter(d => d != null);
    if (_depthVals.length) depth = Math.max(..._depthVals);

    /* sum levels by timestamp bucket across all sites */


======================================================================
24. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    /* ── aggregate all filtered rows ── */
    const activeRows = rows || currentRows();
    if (!activeRows.length) { _showEmpty('No sensors match current filters'); return; }

    /* sum levels by timestamp bucket across all sites */
--- NEW ---
    /* ── aggregate all filtered rows ── */
    const activeRows = rows || currentRows();
    if (!activeRows.length) { _showEmpty('No sensors match current filters'); return; }

    const _depthSites = cellPairs && cellPairs.length ? cellPairs.map(p => BY_SITE[p.site]) : activeRows;
    const _depthVals  = _depthSites.map(r => r?.manhole_depth).filter(d => d != null);
    if (_depthVals.length) depth = Math.max(..._depthVals);

    /* sum levels by timestamp bucket across all sites */


======================================================================
25. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  let data, depth = null, chartLabel, yLabel;
--- NEW ---
  let data, depth = null, depthLineData = null, chartLabel, yLabel;


======================================================================
26. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    const _depthSites = cellPairs && cellPairs.length ? cellPairs.map(p => BY_SITE[p.site]) : activeRows;
    const _depthVals  = _depthSites.map(r => r?.manhole_depth).filter(d => d != null);
    if (_depthVals.length) depth = Math.max(..._depthVals);

    /* sum levels by timestamp bucket across all sites */
    const buckets = new Map();
    if (cellPairs && cellPairs.length) {
      for (const pair of cellPairs) {
        for (const [ts, v] of readingsFor(pair.site, pair.week)) {
          buckets.set(ts, (buckets.get(ts) || 0) + v);
        }
      }
    } else {
      for (const r of activeRows) {
        const weeks = weekList.length ? weekList : [null];
        for (const wk of weeks) {
          for (const [ts, v] of readingsFor(r.site_name, wk)) {
            buckets.set(ts, (buckets.get(ts) || 0) + v);
          }
        }
      }
    }
    if (!buckets.size) { _showEmpty('No sensor readings available'); return; }

    data       = Array.from(buckets).sort((a, b) => a[0] - b[0]).map(([ts, v]) => ({ x: ts, y: v }));
    chartLabel = `Sum — ${activeRows.length} sensor${activeRows.length !== 1 ? 's' : ''}`;
    yLabel     = 'Sum Level (in)';
    document.getElementById('chart-site').textContent = `— ${activeRows.length} sensors` + (weekList.length ? ` · ${weekList.join(', ')}` : '');
--- NEW ---
    /* sum levels by timestamp bucket, track max manhole depth per timestamp */
    const buckets      = new Map();
    const depthBuckets = new Map();
    if (cellPairs && cellPairs.length) {
      for (const pair of cellPairs) {
        const mhd = BY_SITE[pair.site]?.manhole_depth ?? null;
        for (const [ts, v] of readingsFor(pair.site, pair.week)) {
          buckets.set(ts, (buckets.get(ts) || 0) + v);
          if (mhd != null) depthBuckets.set(ts, Math.max(depthBuckets.get(ts) ?? 0, mhd));
        }
      }
    } else {
      for (const r of activeRows) {
        const mhd  = r.manhole_depth ?? null;
        const weeks = weekList.length ? weekList : [null];
        for (const wk of weeks) {
          for (const [ts, v] of readingsFor(r.site_name, wk)) {
            buckets.set(ts, (buckets.get(ts) || 0) + v);
            if (mhd != null) depthBuckets.set(ts, Math.max(depthBuckets.get(ts) ?? 0, mhd));
          }
        }
      }
    }
    if (!buckets.size) { _showEmpty('No sensor readings available'); return; }

    data = Array.from(buckets).sort((a, b) => a[0] - b[0]).map(([ts, v]) => ({ x: ts, y: v }));
    if (depthBuckets.size) depthLineData = Array.from(depthBuckets).sort((a, b) => a[0] - b[0]).map(([ts, d]) => ({ x: ts, y: d }));
    chartLabel = `Sum — ${activeRows.length} sensor${activeRows.length !== 1 ? 's' : ''}`;
    yLabel     = 'Sum Level (in)';
    document.getElementById('chart-site').textContent = `— ${activeRows.length} sensors` + (weekList.length ? ` · ${weekList.join(', ')}` : '');


======================================================================
27. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  if (depth != null) datasets.push({
    type: 'line',
    label: 'Manhole Depth',
    data: [{ x: data[0].x, y: depth }, { x: data[data.length - 1].x, y: depth }],
    borderColor: 'rgba(230,165,46,0.85)', borderWidth: 1.5,
    borderDash: [6, 4], pointRadius: 0, fill: false, order: 0,
  });
--- NEW ---
  const manholeData = depthLineData
    ? depthLineData
    : (depth != null ? [{ x: data[0].x, y: depth }, { x: data[data.length - 1].x, y: depth }] : null);
  if (manholeData) datasets.push({
    type: 'line',
    label: 'Manhole Depth',
    data: manholeData,
    borderColor: 'rgba(230,165,46,0.85)', borderWidth: 1.5,
    borderDash: [6, 4], pointRadius: 0, fill: false, order: 0,
  });


======================================================================
28. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    /* sum levels by timestamp bucket, track max manhole depth per timestamp */
    const buckets      = new Map();
    const depthBuckets = new Map();
    if (cellPairs && cellPairs.length) {
      for (const pair of cellPairs) {
        const mhd = BY_SITE[pair.site]?.manhole_depth ?? null;
        for (const [ts, v] of readingsFor(pair.site, pair.week)) {
          buckets.set(ts, (buckets.get(ts) || 0) + v);
          if (mhd != null) depthBuckets.set(ts, Math.max(depthBuckets.get(ts) ?? 0, mhd));
        }
      }
    } else {
      for (const r of activeRows) {
        const mhd  = r.manhole_depth ?? null;
        const weeks = weekList.length ? weekList : [null];
        for (const wk of weeks) {
          for (const [ts, v] of readingsFor(r.site_name, wk)) {
            buckets.set(ts, (buckets.get(ts) || 0) + v);
            if (mhd != null) depthBuckets.set(ts, Math.max(depthBuckets.get(ts) ?? 0, mhd));
          }
        }
      }
    }
    if (!buckets.size) { _showEmpty('No sensor readings available'); return; }

    data = Array.from(buckets).sort((a, b) => a[0] - b[0]).map(([ts, v]) => ({ x: ts, y: v }));
    if (depthBuckets.size) depthLineData = Array.from(depthBuckets).sort((a, b) => a[0] - b[0]).map(([ts, d]) => ({ x: ts, y: d }));
--- NEW ---
    /* sum levels by timestamp bucket, track max manhole depth per day */
    const buckets    = new Map();
    const depthByDay = new Map();
    const DAY_MS     = 86400000;
    const dayOf      = ts => Math.floor(ts / DAY_MS) * DAY_MS;
    if (cellPairs && cellPairs.length) {
      for (const pair of cellPairs) {
        const mhd = BY_SITE[pair.site]?.manhole_depth ?? null;
        for (const [ts, v] of readingsFor(pair.site, pair.week)) {
          buckets.set(ts, (buckets.get(ts) || 0) + v);
          if (mhd != null) depthByDay.set(dayOf(ts), Math.max(depthByDay.get(dayOf(ts)) ?? 0, mhd));
        }
      }
    } else {
      for (const r of activeRows) {
        const mhd  = r.manhole_depth ?? null;
        const weeks = weekList.length ? weekList : [null];
        for (const wk of weeks) {
          for (const [ts, v] of readingsFor(r.site_name, wk)) {
            buckets.set(ts, (buckets.get(ts) || 0) + v);
            if (mhd != null) depthByDay.set(dayOf(ts), Math.max(depthByDay.get(dayOf(ts)) ?? 0, mhd));
          }
        }
      }
    }
    if (!buckets.size) { _showEmpty('No sensor readings available'); return; }

    data = Array.from(buckets).sort((a, b) => a[0] - b[0]).map(([ts, v]) => ({ x: ts, y: v }));
    if (depthByDay.size) depthLineData = data.map(pt => ({ x: pt.x, y: depthByDay.get(dayOf(pt.x)) ?? null })).filter(pt => pt.y != null);


======================================================================
29. Write -> ADS\review-manhole-depth.md
======================================================================
# Manhole Depth Investigation — ADS Detail Chart

## What PBI Shows
- Single sensor: flat horizontal line at that sensor's `manhole_depth` value
- Multi-select (e.g. AR007027=88.5in + AS002073=50.0in): line oscillates between 88.5 and 50.0 throughout the timeline

## Root Cause of Oscillation
PBI plots `Max(wwip_api_ads_site_metadata.manhole_depth)` on the Y2 axis using **raw, non-resampled timestamps** from `wwip_api_ads.datetime`. Because two sensors never report at the exact same second, at each raw timestamp only one sensor is in the filter context — so the max depth equals that sensor's depth. The line alternates between the two depths as the sensors alternate reporting.

## HTML Dashboard Behavior
The HTML uses **15-minute resampled buckets**. Both sensors' readings collapse into the same bucket, so both depths are in context at every timestamp → Max = 88.5 → flat line. The per-timestamp `depthBuckets` logic is correct in principle but doesn't oscillate because the resampling erases the per-sensor timestamp separation.

## Data vs. Presentation
Unresolved: unclear whether gen_data.py resamples all sensors to a shared grid (data issue) or whether sensors retain different timestamps that the chart code is merging (presentation issue). Checking a slice of data.js for AR007027 vs AS002073 would confirm.

## Current State (ADS)
- Single-sensor: depth shows as flat line ✓
- Multi-select: depth shows as flat line at Max of selected sensors' depths (technically correct reference, but not matching PBI oscillation)

## Decision
Deferred — replicate PBI oscillation later once data granularity question is resolved. Current flat-max behavior is acceptable for now.



======================================================================
30. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  <button class="subtab" data-tab="monthly">Monthly Level Trend</button>
</nav>
--- NEW ---
</nav>


======================================================================
31. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
  <button class="subtab" data-tab="monthly">Monthly Level Trend</button>
</nav>
--- NEW ---
</nav>


======================================================================
32. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
  <button class="subtab" data-tab="monthly">Monthly Level Trend</button>
</nav>
--- NEW ---
</nav>


======================================================================
33. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---

<!-- ══ MONTHLY TREND PANE ═══════════════════════════════════════════════ -->
<div class="tab-pane" id="pane-monthly">
  <div class="trend-topbar">
    <div>
      <div class="trend-title">Monthly Level Trend</div>
      <div class="trend-sub">Count of sensors by DQS class per month</div>
    </div>
    <div class="topbar-actions">
      <span class="version-pill" id="mt-refresh" style="font-size:13px;height:34px;">—</span>
      <span class="version-pill" style="background:rgba(62,199,194,0.14);border-color:rgba(62,199,194,0.3);height:34px;font-size:13px;">
        <span class="pill-dot"></span><span id="mt-count">—</span>&nbsp;sensors
      </span>
    </div>
  </div>
  <div class="trend-chart-area">
    <canvas id="monthly-canvas"></canvas>
  </div>
</div>

--- NEW ---




======================================================================
34. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---

<!-- ══ MONTHLY TREND PANE ═══════════════════════════════════════════════ -->
<div class="tab-pane" id="pane-monthly">
  <div class="trend-topbar">
    <div>
      <div class="trend-title">Monthly Level Trend</div>
      <div class="trend-sub">Count of sensors by DQS class per month</div>
    </div>
    <div class="topbar-actions">
      <span class="version-pill" id="mt-refresh" style="font-size:13px;height:34px;">—</span>
      <span class="version-pill" style="background:rgba(62,199,194,0.14);border-color:rgba(62,199,194,0.3);height:34px;font-size:13px;">
        <span class="pill-dot"></span><span id="mt-count">—</span>&nbsp;sensors
      </span>
    </div>
  </div>
  <div class="trend-chart-area">
    <canvas id="monthly-canvas"></canvas>
  </div>
</div>

--- NEW ---




======================================================================
35. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---

<!-- ══ MONTHLY TREND PANE ═══════════════════════════════════════════════ -->
<div class="tab-pane" id="pane-monthly">
  <div class="trend-topbar">
    <div>
      <div class="trend-title">Monthly Level Trend</div>
      <div class="trend-sub">Count of sensors by DQS class per month</div>
    </div>
    <div class="topbar-actions">
      <span class="version-pill" id="mt-refresh" style="font-size:13px;height:34px;">—</span>
      <span class="version-pill" style="background:rgba(62,199,194,0.14);border-color:rgba(62,199,194,0.3);height:34px;font-size:13px;">
        <span class="pill-dot"></span><span id="mt-count">—</span>&nbsp;sensors
      </span>
    </div>
  </div>
  <div class="trend-chart-area">
    <canvas id="monthly-canvas"></canvas>
  </div>
</div>

--- NEW ---




======================================================================
36. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
      if (btn.dataset.tab === 'monthly') { buildMonthlyChart(); }

--- NEW ---




======================================================================
37. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
      if (btn.dataset.tab === 'monthly') { buildMonthlyChart(); }

--- NEW ---




======================================================================
38. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
      if (btn.dataset.tab === 'monthly') { buildMonthlyChart(); }

--- NEW ---




======================================================================
39. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---

/* ── Monthly Level Trend ─────────────────────────────────────────────── */
let monthlyChart = null;
function buildMonthlyChart() {
  if (monthlyChart) return;   /* already built */

  document.getElementById('mt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('mt-count').textContent   = window.DQS_ROWS.length;

  /* group weeks into months — track sum + count to compute average */
  const weeklyCounts  = computeWeeklyCounts();
  const monthOrder    = [];
  const monthSums     = {};   /* { "Jan 2026": { Good:sum, ... } } */
  const monthWeekCnt  = {};   /* { "Jan 2026": n } */

  for (const wk of window.WEEKS) {
    const d   = weekKeyToDate(wk);
    const lbl = d ? d.toLocaleDateString('en-US', { month: 'short', year: 'numeric' }) : wk;
    if (!monthSums[lbl]) {
      monthSums[lbl]    = { Good: 0, Moderate: 0, Critical: 0, No_Data: 0 };
      monthWeekCnt[lbl] = 0;
      monthOrder.push(lbl);
    }
    monthWeekCnt[lbl]++;
    for (const cls of TREND_CLASSES) {
      monthSums[lbl][cls] += weeklyCounts[wk][cls];
    }
  }

  const xLabels  = monthOrder;
  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            monthOrder.map(mo => Math.round(monthSums[mo][cls] / monthWeekCnt[mo])),
    backgroundColor: TREND_COLORS[cls],
    borderRadius:    4,
    borderSkipped:   false,
  }));

  requestAnimationFrame(() => {
    monthlyChart = new Chart(
      document.getElementById('monthly-canvas').getContext('2d'),
      {
        type: 'bar',
        data: { labels: xLabels, datasets },
        options: trendChartOptions(xLabels),
        plugins: [ChartDataLabels],
      }
    );
  });
}
--- NEW ---



======================================================================
40. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---

/* ── Monthly Level Trend ─────────────────────────────────────────────── */
let monthlyChart = null;
function buildMonthlyChart() {
  if (monthlyChart) return;

  document.getElementById('mt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('mt-count').textContent   = window.TREND_SENSOR_COUNT || window.DQS_ROWS.length;

  const allWeeks     = window.WEEKS;
  const weeklyCounts = computeWeeklyCounts(allWeeks);
  const monthOrder   = [];
  const monthSums    = {};
  const monthWeekCnt = {};

  for (const wk of allWeeks) {
    const d   = weekKeyToDate(wk);
    const lbl = d ? d.toLocaleDateString('en-US', { month: 'short', year: 'numeric' }) : wk;
    if (!monthSums[lbl]) {
      monthSums[lbl]    = { Good: 0, Moderate: 0, Critical: 0, No_Data: 0 };
      monthWeekCnt[lbl] = 0;
      monthOrder.push(lbl);
    }
    monthWeekCnt[lbl]++;
    for (const cls of TREND_CLASSES) monthSums[lbl][cls] += weeklyCounts[wk][cls];
  }

  const xLabels  = monthOrder;
  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            monthOrder.map(mo => Math.round(monthSums[mo][cls] / monthWeekCnt[mo])),
    backgroundColor: TREND_COLORS[cls],
    borderRadius:    4,
    borderSkipped:   false,
  }));

  requestAnimationFrame(() => {
    monthlyChart = new Chart(
      document.getElementById('monthly-canvas').getContext('2d'),
      { type: 'bar', data: { labels: xLabels, datasets }, options: trendChartOptions(), plugins: [ChartDataLabels] }
    );
  });
}
--- NEW ---



======================================================================
41. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---

/* ── Monthly Level Trend ─────────────────────────────────────────────── */
let monthlyChart = null;
function buildMonthlyChart() {
  if (monthlyChart) return;

  document.getElementById('mt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('mt-count').textContent   = window.TREND_SENSOR_COUNT || window.DQS_ROWS.length;

  const weeklyCounts = computeWeeklyCounts();
  const monthOrder   = [], monthSums = {}, monthWeekCnt = {};

  for (const wk of window.WEEKS) {
    const d   = weekKeyToDate(wk);
    const lbl = d ? d.toLocaleDateString('en-US', { month: 'short', year: 'numeric' }) : wk;
    if (!monthSums[lbl]) {
      monthSums[lbl] = { Good: 0, Moderate: 0, Critical: 0, No_Data: 0 };
      monthWeekCnt[lbl] = 0;
      monthOrder.push(lbl);
    }
    monthWeekCnt[lbl]++;
    for (const cls of TREND_CLASSES) monthSums[lbl][cls] += weeklyCounts[wk][cls];
  }

  const xLabels  = monthOrder.slice(-12);
  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            xLabels.map(mo => Math.round(monthSums[mo][cls] / monthWeekCnt[mo])),
    backgroundColor: TREND_COLORS[cls],
    borderRadius: 4, borderSkipped: false,
  }));

  requestAnimationFrame(() => {
    monthlyChart = new Chart(
      document.getElementById('monthly-canvas').getContext('2d'),
      { type: 'bar', data: { labels: xLabels, datasets }, options: trendChartOptions(xLabels), plugins: [ChartDataLabels] }
    );
  });
}
--- NEW ---



======================================================================
42. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  <div class="trend-topbar">
    <div>
      <div class="trend-title">Week Level Trend</div>
      <div class="trend-sub">Count of sensors by DQS class per week</div>
    </div>
    <div class="topbar-actions">
      <span class="version-pill" id="wt-refresh" style="font-size:13px;height:34px;">—</span>
      <span class="version-pill" style="background:rgba(62,199,194,0.14);border-color:rgba(62,199,194,0.3);height:34px;font-size:13px;">
        <span class="pill-dot"></span><span id="wt-count">—</span>&nbsp;sensors
      </span>
    </div>
  </div>
--- NEW ---
  <div style="padding:10px 24px 0;font-size:13px;color:var(--muted);">Count of sensors by DQS class per week</div>


======================================================================
43. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
  <div class="trend-topbar">
    <div>
      <div class="trend-title">Week Level Trend</div>
      <div class="trend-sub">Count of sensors by DQS class per week</div>
    </div>
    <div class="topbar-actions">
      <span class="version-pill" id="wt-refresh" style="font-size:13px;height:34px;">—</span>
      <span class="version-pill" style="background:rgba(62,199,194,0.14);border-color:rgba(62,199,194,0.3);height:34px;font-size:13px;">
        <span class="pill-dot"></span><span id="wt-count">—</span>&nbsp;sensors
      </span>
    </div>
  </div>
--- NEW ---
  <div style="padding:10px 24px 0;font-size:13px;color:var(--muted);">Count of sensors by DQS class per week</div>


======================================================================
44. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
  <div class="trend-topbar">
    <div>
      <div class="trend-title">Week Level Trend</div>
      <div class="trend-sub">Count of sensors by DQS class per week</div>
    </div>
    <div class="topbar-actions">
      <span class="version-pill" id="wt-refresh" style="font-size:13px;height:34px;">—</span>
      <span class="version-pill" style="background:rgba(62,199,194,0.14);border-color:rgba(62,199,194,0.3);height:34px;font-size:13px;">
        <span class="pill-dot"></span><span id="wt-count">—</span>&nbsp;sensors
      </span>
    </div>
  </div>
--- NEW ---
  <div style="padding:10px 24px 0;font-size:13px;color:var(--muted);">Count of sensors by DQS class per week</div>


======================================================================
45. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
  document.getElementById('wt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('wt-count').textContent   = window.DQS_ROWS.length;

  const weeklyCounts
--- NEW ---
  const weeklyCounts


======================================================================
46. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
  document.getElementById('wt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('wt-count').textContent   = window.TREND_SENSOR_COUNT || window.DQS_ROWS.length;

  const allWeeks
--- NEW ---
  const allWeeks


======================================================================
47. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
  document.getElementById('wt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('wt-count').textContent   = window.TREND_SENSOR_COUNT || window.DQS_ROWS.length;

  const trendWeeks
--- NEW ---
  const trendWeeks


======================================================================
48. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
  document.getElementById('wt-refresh').textContent = 'Last refresh: ' + window.LAST_REFRESH;
  document.getElementById('wt-count').textContent   = window.TREND_SENSOR_COUNT || window.DQS_ROWS.length;

  /* use TREND_WEEKS from data.js (YR25/YR26 only, excluding bad weeks) */
--- NEW ---
  /* use TREND_WEEKS from data.js (YR25/YR26 only, excluding bad weeks) */


======================================================================
49. Write -> ADS\review-WeekLevelTrend.md
======================================================================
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
| Visual (count card) | A_LONG_YRyyW_AllSCsites.site_name | NOT IN (null, 'WD102042Z') | ⚠️ gen_data.py excludes 'WD102042' (no


======================================================================
50. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    .trend-chart-area { flex:1; min-height:0; padding:20px 24px 16px; position:relative; }
    .trend-chart-area canvas { position:absolute; inset:20px 24px 16px; }
--- NEW ---
    .trend-chart-area { flex:1; min-height:0; overflow-x:auto; overflow-y:hidden; }
    .trend-chart-area canvas { display:block; }


======================================================================
51. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
    .trend-chart-area { flex:1; min-height:0; padding:20px 24px 16px; position:relative; }
    .trend-chart-area canvas { position:absolute; inset:20px 24px 16px; }
--- NEW ---
    .trend-chart-area { flex:1; min-height:0; overflow-x:auto; overflow-y:hidden; }
    .trend-chart-area canvas { display:block; }


======================================================================
52. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
    .trend-chart-area { flex:1; min-height:0; padding:20px 24px 16px; position:relative; }
    .trend-chart-area canvas { position:absolute; inset:20px 24px 16px; }
--- NEW ---
    .trend-chart-area { flex:1; min-height:0; overflow-x:auto; overflow-y:hidden; }
    .trend-chart-area canvas { display:block; }


======================================================================
53. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
/* count sensors per week per class */
function computeWeeklyCounts() {
  const result = {};
  for (const wk of window.WEEKS) {
    const c = { Good: 0, Moderate: 0, Critical: 0, No_Data: 0 };
    for (const row of window.DQS_ROWS) {
      const cls = (row.weeks[wk] || {}).class || 'No_Data';
      if (c[cls] !== undefined) c[cls]++; else c.No_Data++;
    }
    result[wk] = c;
  }
  return result;
}
--- NEW ---
/* count sensors per week per class */
function computeWeeklyCounts(weeks) {
  const wkList = weeks || window.WEEKS;
  const result = {};
  for (const wk of wkList) {
    const c = { Good: 0, Moderate: 0, Critical: 0, No_Data: 0 };
    for (const row of window.DQS_ROWS) {
      const cls = (row.weeks[wk] || {}).class || 'No_Data';
      if (c[cls] !== undefined) c[cls]++; else c.No_Data++;
    }
    result[wk] = c;
  }
  return result;
}


======================================================================
54. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
/* ── Week Level Trend ────────────────────────────────────────────────── */
let weeklyChart = null;
function buildWeeklyChart() {
  if (weeklyChart) return;   /* already built */

  const weeklyCounts = computeWeeklyCounts();
  const xLabels  = window.WEEKS.map(wk => wk.replace('YR', ''));

  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            window.WEEKS.map(wk => weeklyCounts[wk][cls]),
    backgroundColor: TREND_COLORS[cls],
    borderRadius:    3,
    borderSkipped:   false,
  }));

  requestAnimationFrame(() => {
    weeklyChart = new Chart(
      document.getElementById('weekly-canvas').getContext('2d'),
      {
        type: 'bar',
        data: { labels: xLabels, datasets },
        options: trendChartOptions(xLabels),
        plugins: [ChartDataLabels],
      }
    );
  });
}
--- NEW ---
/* ── Week Level Trend ────────────────────────────────────────────────── */
let weeklyChart = null;
function buildWeeklyChart() {
  if (weeklyChart) return;

  const trendWeeks   = window.TREND_WEEKS || window.WEEKS;
  const weeklyCounts = computeWeeklyCounts(trendWeeks);
  const xLabels      = trendWeeks.map(wk => wk.replace('YR', ''));

  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            trendWeeks.map(wk => weeklyCounts[wk][cls]),
    backgroundColor: TREND_COLORS[cls],
    borderRadius:    3,
    borderSkipped:   false,
  }));

  const canvas = document.getElementById('weekly-canvas');
  const area   = canvas.closest('.trend-chart-area');
  const w = Math.max(area.clientWidth, trendWeeks.length * 44);
  const h = area.clientHeight;
  canvas.width  = w;  canvas.height  = h;
  canvas.style.width = w + 'px';  canvas.style.height = h + 'px';

  requestAnimationFrame(() => {
    weeklyChart = new Chart(canvas.getContext('2d'), {
      type: 'bar',
      data: { labels: xLabels, datasets },
      options: { ...trendChartOptions(xLabels), responsive: false },
      plugins: [ChartDataLabels],
    });
  });
}


======================================================================
55. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
/* ── Week Level Trend ────────────────────────────────────────────────── */
let weeklyChart = null;
function buildWeeklyChart() {
  if (weeklyChart) return;

  /* use TREND_WEEKS from data.js (YR25/YR26 only, excluding bad weeks) */
  const trendWeeks   = window.TREND_WEEKS || window.WEEKS.slice(-26);
  const weeklyCounts = computeWeeklyCounts(trendWeeks);
  const xLabels      = trendWeeks.map(wk => wk.replace('YR', ''));

  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            trendWeeks.map(wk => weeklyCounts[wk][cls]),
    backgroundColor: TREND_COLORS[cls],
    borderRadius:    3,
    borderSkipped:   false,
  }));

  requestAnimationFrame(() => {
    weeklyChart = new Chart(
      document.getElementById('weekly-canvas').getContext('2d'),
      { type: 'bar', data: { labels: xLabels, datasets }, options: trendChartOptions(), plugins: [ChartDataLabels] }
    );
  });
}
--- NEW ---
/* ── Week Level Trend ────────────────────────────────────────────────── */
let weeklyChart = null;
function buildWeeklyChart() {
  if (weeklyChart) return;

  const trendWeeks   = window.TREND_WEEKS || window.WEEKS;
  const weeklyCounts = computeWeeklyCounts(trendWeeks);
  const xLabels      = trendWeeks.map(wk => wk.replace('YR', ''));

  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            trendWeeks.map(wk => weeklyCounts[wk][cls]),
    backgroundColor: TREND_COLORS[cls],
    borderRadius:    3,
    borderSkipped:   false,
  }));

  const canvas = document.getElementById('weekly-canvas');
  const area   = canvas.closest('.trend-chart-area');
  const w = Math.max(area.clientWidth, trendWeeks.length * 44);
  const h = area.clientHeight;
  canvas.width  = w;  canvas.height  = h;
  canvas.style.width = w + 'px';  canvas.style.height = h + 'px';

  requestAnimationFrame(() => {
    weeklyChart = new Chart(canvas.getContext('2d'), {
      type: 'bar',
      data: { labels: xLabels, datasets },
      options: { ...trendChartOptions(), responsive: false },
      plugins: [ChartDataLabels],
    });
  });
}


======================================================================
56. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
/* ── Week Level Trend ────────────────────────────────────────────────── */
let weeklyChart = null;
function buildWeeklyChart() {
  if (weeklyChart) return;

  const trendWeeks   = window.WEEKS.slice(-26);
  const weeklyCounts = computeWeeklyCounts(trendWeeks);
  const xLabels      = trendWeeks.map(wk => wk.replace('YR', ''));

  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            trendWeeks.map(wk => weeklyCounts[wk][cls]),
    backgroundColor: TREND_COLORS[cls],
    borderRadius: 3, borderSkipped: false,
  }));

  requestAnimationFrame(() => {
    weeklyChart = new Chart(
      document.getElementById('weekly-canvas').getContext('2d'),
      { type: 'bar', data: { labels: xLabels, datasets }, options: trendChartOptions(xLabels), plugins: [ChartDataLabels] }
    );
  });
}
--- NEW ---
/* ── Week Level Trend ────────────────────────────────────────────────── */
let weeklyChart = null;
function buildWeeklyChart() {
  if (weeklyChart) return;

  const trendWeeks   = window.TREND_WEEKS || window.WEEKS;
  const weeklyCounts = computeWeeklyCounts(trendWeeks);
  const xLabels      = trendWeeks.map(wk => wk.replace('YR', ''));

  const datasets = TREND_CLASSES.map(cls => ({
    label:           TREND_LABELS[cls],
    data:            trendWeeks.map(wk => weeklyCounts[wk][cls]),
    backgroundColor: TREND_COLORS[cls],
    borderRadius: 3, borderSkipped: false,
  }));

  const canvas = document.getElementById('weekly-canvas');
  const area   = canvas.closest('.trend-chart-area');
  const w = Math.max(area.clientWidth, trendWeeks.length * 44);
  const h = area.clientHeight;
  canvas.width  = w;  canvas.height  = h;
  canvas.style.width = w + 'px';  canvas.style.height = h + 'px';

  requestAnimationFrame(() => {
    weeklyChart = new Chart(canvas.getContext('2d'), {
      type: 'bar',
      data: { labels: xLabels, datasets },
      options: { ...trendChartOptions(xLabels), responsive: false },
      plugins: [ChartDataLabels],
    });
  });
}


======================================================================
57. Edit -> ADS\gen_data.py
======================================================================
--- OLD ---
EXCLUDE_WEEKS = {'YR26W13'}
WEEKS = [w for w in sorted(dqs['WeekKey'].dropna().unique(), key=week_sort_key)
         if w not in EXCLUDE_WEEKS]
WEEKS = WEEKS[-50:]  # pivot TopN 50 most recent weeks
--- NEW ---
EXCLUDE_WEEKS = {'YR26W13'}
WEEKS = [w for w in sorted(dqs['WeekKey'].dropna().unique(), key=week_sort_key)
         if w not in EXCLUDE_WEEKS]
WEEKS = WEEKS[-50:]  # pivot TopN 50 most recent weeks
TREND_WEEKS = [w for w in WEEKS if 'YR25' in w or 'YR26' in w]  # matches PBI WeekKey filter


======================================================================
58. Edit -> ADS\gen_data.py
======================================================================
--- OLD ---
    f"window.WEEKS = {json.dumps(WEEKS)};",
    f"window.CURRENT_WEEK = {json.dumps(CURRENT_WEEK)};",
--- NEW ---
    f"window.WEEKS = {json.dumps(WEEKS)};",
    f"window.TREND_WEEKS = {json.dumps(TREND_WEEKS)};",
    f"window.CURRENT_WEEK = {json.dumps(CURRENT_WEEK)};",


======================================================================
59. Edit -> dashboard\ADS\index.html
======================================================================
--- OLD ---
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    scales: {
--- NEW ---
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    layout: { padding: { bottom: 24 } },
    scales: {


======================================================================
60. Edit -> dashboard\SmartCover\index.html
======================================================================
--- OLD ---
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    scales: {
      x: {
--- NEW ---
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    layout: { padding: { bottom: 24 } },
    scales: {
      x: {


======================================================================
61. Edit -> dashboard\USCubed\index.html
======================================================================
--- OLD ---
    responsive: true, maintainAspectRatio: false, animation: false,
    scales: {
--- NEW ---
    responsive: true, maintainAspectRatio: false, animation: false,
    layout: { padding: { bottom: 24 } },
    scales: {


======================================================================
62. Edit -> gen_fleet_data.py
======================================================================
--- OLD ---
# ── Vendor summary (30-day window) ────────────────────────────────────────
print("Building vendor summary...")
vendor_summary = []
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k30[k30["vendor"] == vendor]
--- NEW ---
# ── Vendor summary (90-day window) ────────────────────────────────────────
print("Building vendor summary...")
vendor_summary = []
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k90[k90["vendor"] == vendor]


======================================================================
63. Edit -> gen_fleet_data.py
======================================================================
--- OLD ---
# ── Vendor summary (30-day window) ────────────────────────────────────────
print("Building vendor summary...")
vendor_summary = []
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k30[k30["vendor"] == vendor]
--- NEW ---
# ── Vendor summary (90-day window) ────────────────────────────────────────
print("Building vendor summary...")
vendor_summary = []
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k90[k90["vendor"] == vendor]


======================================================================
64. Edit -> index.html
======================================================================
--- OLD ---
    + '<div class="kpi-popup-row"><span class="kpi-popup-label">Avg Uptime (30d)</span>'
--- NEW ---
    + '<div class="kpi-popup-row"><span class="kpi-popup-label">Avg Uptime (90d)</span>'


======================================================================
65. Edit -> index.html
======================================================================
--- OLD ---
Avg Uptime (30d)
--- NEW ---
Avg Uptime (90d)


======================================================================
66. Edit -> index.html
======================================================================
--- OLD ---
'<span class="kvc-unit"> avg uptime</span></div>'
--- NEW ---
'<span class="kvc-unit"> avg uptime (90d)</span></div>'


======================================================================
67. Edit -> index.html
======================================================================
--- OLD ---
sub:best.avg_uptime.toFixed(1)+'% avg uptime',
--- NEW ---
sub:best.avg_uptime.toFixed(1)+'% avg uptime (90d)',


======================================================================
68. Write -> extract_edits.py
======================================================================
import json, pathlib

path = pathlib.Path(r'C:\Users\C24384\.claude\projects\C--Users-C24384-Documents-projects-Unified-Wastewater-Level-Sensor-Dashboard-dashboard\a8bc1422-3493-4a86-85f8-84b8198f4d20.jsonl')
lines = path.read_text(encoding='utf-8').splitlines()

PREFIX = r'C:\Users\C24384\Documents\projects\Unified Wastewater Level Sensor Dashboard' + '\\'

out = []
for line in lines:
    try:
        obj = json.loads(line)
    except:
        continue
    msg = obj.get('message', {})
    content = msg.get('content', [])
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get('type') == 'tool_use' and block.get('name') in ('Edit', 'Write'):
                inp = block.get('input', {})
                fp  = inp.get('file_path', '')
                if 'Unified Wastewater' in fp:
                    out.append({'name': block['name'], 'file': fp, 'input': inp})

print(f'Relevant edits: {len(out)}')
for i, e in enumerate(out):
    fname = e['file'].replace(PREFIX, '')
    print(f'{i:02d}. {e["name"]:5s} {fname}')

# Write full detail to recovery file
recovery = []
for i, e in enumerate(out):
    fname = e['file'].replace(PREFIX, '')
    recovery.append(f'\n\n{"="*70}')
    recovery.append(f'{i:02d}. {e["name"]} -> {fname}')
    recovery.append('='*70)
    if e['name'] == 'Edit':
        recovery.append('--- OLD ---')
        recovery.append(e['input'].get('old_string', ''))
        recovery.append('--- NEW ---')
        recovery.append(e['input'].get('new_string', ''))
    elif e['name'] == 'Write':
        recovery.append(e['input'].get('content', '')[:2000])

out_path = pathlib.Path(r'C:\Users\C24384\Documents\projects\Unified Wastewater Level Sensor Dashboard\session_recovery.md')
out_path.write_text('\n'.join(recovery), encoding='utf-8')
print(f'\nFull recovery written to {out_path}')
