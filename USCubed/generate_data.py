"""
generate_data.py — Build data-core.js + data-YRxx.js files for USCubed dashboard
Run:  python generate_data.py
Outputs (same folder as this script):
  data-core.js      — DQS_ROWS (last 26 wks) + SENSOR_READINGS + all aggregates
  data-YR25.js      — YR25 weeks outside the core window  (patch file)
  data-YR24.js      — all YR24 weeks                      (patch file)
  data-YR23.js      — all YR23 weeks                      (patch file)
  ... one file per ISO year that has weeks outside core

Patch files extend DQS_ROWS[site].weeks — include them in index.html
<script> tags AFTER data-core.js if deeper pivot history is wanted.
"""

import json, glob, os, math
from datetime import datetime
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent

# ── E: drive paths ────────────────────────────────────────────────────
P_META   = r'E:\processed\api_vendors\uscubed\wwip_api_uscubed_site_metadata'
P_WQ     = r'E:\processed\data_quaility_checker\dqr_us_cubed_weekly_quality'
P_DIAG   = r'E:\processed\data_quaility_checker\dqr_us_cubed_detailed_diagnostics'
P_MAINT  = r'E:\processed\data_quaility_checker\dqr_us_cubed_maintenance_schedule'
P_READ   = r'E:\processed\api_vendors\uscubed\wwip_uscubed_api_and_historical'
P_MH     = r'E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv'

CORE_WEEKS     = 26   # weeks kept per site in data-core.js
PIVOT_WEEKS    = 16   # pivot table column count
READINGS_WEEKS = 2    # weeks of sensor readings (hourly averages)


def read_parquet_folder(path):
    files = glob.glob(os.path.join(path, '*.parquet'))
    if not files:
        raise FileNotFoundError(f'No parquet files in {path}')
    return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)


def _r(v):
    try:
        f = float(v)
        return round(f, 1) if not math.isnan(f) else None
    except (TypeError, ValueError):
        return None


# ─────────────────────────────────────────────────────────────────────
print('Loading source tables...')
meta   = read_parquet_folder(P_META)
wq     = read_parquet_folder(P_WQ)
diag   = read_parquet_folder(P_DIAG)
maint  = read_parquet_folder(P_MAINT)
reads  = read_parquet_folder(P_READ)
mh     = pd.read_csv(P_MH, encoding='cp1252', encoding_errors='replace', low_memory=False,
                     usecols=['MH_NUMBER', 'SERVICE_AR', 'METERBASIN'])

print(f'  meta:  {len(meta):,} rows | {meta["site_id"].nunique():,} sites')
print(f'  wq:    {len(wq):,} rows | {wq["site_id"].nunique():,} sites | {wq["weekkey"].nunique()} weeks')
print(f'  diag:  {len(diag):,} rows')
print(f'  maint: {len(maint):,} rows')
print(f'  reads: {len(reads):,} rows')
print(f'  mh:    {len(mh):,} rows')

# ── Week list ─────────────────────────────────────────────────────────
all_weeks       = sorted(wq['weekkey'].dropna().unique().tolist())
current_week    = all_weeks[-1]
core_week_set   = set(all_weeks[-CORE_WEEKS:])
pivot_week_list = all_weeks[-PIVOT_WEEKS:]
last_refresh    = datetime.now().strftime('%Y-%m-%d %H:%M')

# Group weeks outside core by ISO-year prefix (YR21, YR22, ...)
hist_by_year = {}
for wk in all_weeks:
    if wk not in core_week_set:
        yr = wk[:4]   # 'YR25', 'YR24', ...
        hist_by_year.setdefault(yr, []).append(wk)

print(f'\nAll weeks: {all_weeks[0]} → {current_week} ({len(all_weeks)} total)')
print(f'Core weeks: last {CORE_WEEKS} ({all_weeks[-CORE_WEEKS]} → {current_week})')
print(f'History files to write: {sorted(hist_by_year.keys())}')

# ── Site metadata (latest record per site) ────────────────────────────
meta_latest = (
    meta.sort_values('requested_datetime', ascending=False)
        .drop_duplicates('site_id')
        [['site_id', 'site_name', 'latitude', 'longitude', 'manhole_depth']]
)

# ── Manholes join ─────────────────────────────────────────────────────
mh_slim = (mh.drop_duplicates('MH_NUMBER')
             .rename(columns={'MH_NUMBER': 'site_name',
                               'SERVICE_AR': 'service_area',
                               'METERBASIN': 'meter_basin'}))

# ── Maintenance set ───────────────────────────────────────────────────
maint_set = set(zip(maint['site_id'].astype(str), maint['weekkey'].astype(str)))

# ── Weekly quality lookup ─────────────────────────────────────────────
print('\nBuilding weekly quality lookup...')
wq2 = wq[['site_id', 'weekkey', 'dqs', 'class']].copy().rename(columns={'class': 'dqs_class'})
wq2['dqs'] = pd.to_numeric(wq2['dqs'], errors='coerce')
wq_lookup = {}
for row in wq2.itertuples(index=False):
    sid = int(row.site_id)
    wq_lookup.setdefault(sid, {})[row.weekkey] = {
        'dqs':   _r(row.dqs),
        'class': row.dqs_class or 'No_Data',
    }

# ── Diagnostics lookup (mean per site+week across periods) ────────────
print('Building diagnostics lookup...')
diag2 = (diag[['site_id', 'weekkey', 'data_completeness', 'data_downtime', 'spike_pct', 'flatline_pct']]
         .copy())
for c in ['data_completeness', 'data_downtime', 'spike_pct', 'flatline_pct']:
    diag2[c] = pd.to_numeric(diag2[c], errors='coerce')
diag_agg = diag2.groupby(['site_id', 'weekkey'], as_index=False).mean(numeric_only=True)
diag_lookup = {}
for row in diag_agg.itertuples(index=False):
    sid = int(row.site_id)
    diag_lookup.setdefault(sid, {})[row.weekkey] = {
        'completeness': _r(row.data_completeness),
        'downtime':     _r(row.data_downtime),
        'spike':        _r(row.spike_pct),
        'flatline':     _r(row.flatline_pct),
    }

# ── Sensor readings (hourly averages, last N weeks) ───────────────────
print(f'Building sensor readings (last {READINGS_WEEKS} weeks, hourly)...')
reads['datetime'] = pd.to_datetime(reads['datetime'])
cutoff = reads['datetime'].max() - pd.Timedelta(weeks=READINGS_WEEKS)
reads_recent = reads[reads['datetime'] >= cutoff].copy()
reads_recent['hour'] = reads_recent['datetime'].dt.floor('h')
reads_hourly = (reads_recent.dropna(subset=['level'])
                             .groupby(['site_name', 'hour'], as_index=False)['level'].mean())
reads_hourly['ts'] = reads_hourly['hour'].astype('int64') // 10**6

readings_lookup = {}
for (site_name,), grp in reads_hourly.groupby(['site_name']):
    grp_sorted = grp.sort_values('ts')
    readings_lookup[site_name] = [[int(r.ts), round(float(r.level), 2)]
                                   for r in grp_sorted.itertuples(index=False)]
print(f'  {len(readings_lookup):,} sites with readings')

# ── Build week entry dict ─────────────────────────────────────────────
def make_week_entry(sid, wk):
    wq_e   = wq_lookup.get(sid, {}).get(wk, {})
    diag_e = diag_lookup.get(sid, {}).get(wk, {})
    if not wq_e and (str(sid), wk) not in maint_set:
        return None
    return {
        'class':        wq_e.get('class', 'No_Data'),
        'dqs':          wq_e.get('dqs'),
        'completeness': diag_e.get('completeness'),
        'downtime':     diag_e.get('downtime'),
        'spike':        diag_e.get('spike'),
        'flatline':     diag_e.get('flatline'),
        'maint':        (str(sid), wk) in maint_set,
    }

# ── Assemble DQS_ROWS (core weeks only) ──────────────────────────────
print('Assembling DQS_ROWS...')
active_site_ids = set(wq_lookup.keys())
dqs_rows = []
site_name_to_sid = {}

for _, m_row in meta_latest.iterrows():
    sid = int(m_row['site_id'])
    if sid not in active_site_ids:
        continue

    site_name = str(m_row['site_name']) if pd.notna(m_row['site_name']) else f'SITE-{sid}'
    site_name_to_sid[site_name] = sid

    mh_match = mh_slim[mh_slim['site_name'] == site_name]
    svc  = str(mh_match['service_area'].iloc[0]) if len(mh_match) else ''
    bsn  = str(mh_match['meter_basin'].iloc[0])  if len(mh_match) else ''
    svc  = '' if svc in ('nan', 'None') else svc
    bsn  = '' if bsn in ('nan', 'None') else bsn

    lat   = _r(m_row['latitude'])
    lon   = _r(m_row['longitude'])
    depth = _r(m_row['manhole_depth'])

    # Core weeks only
    core_weeks = {}
    for wk in all_weeks[-CORE_WEEKS:]:
        entry = make_week_entry(sid, wk)
        if entry:
            core_weeks[wk] = entry

    if not core_weeks:
        continue

    cur = core_weeks.get(current_week, {})
    dqs_rows.append({
        'site_name':     site_name,
        'service_area':  svc,
        'meter_basin':   bsn,
        'lat':           lat,
        'lon':           lon,
        'manhole_depth': depth,
        'current_class': cur.get('class', 'No_Data'),
        'current_dqs':   cur.get('dqs'),
        'current': {
            'completeness': cur.get('completeness'),
            'downtime':     cur.get('downtime'),
            'spike':        cur.get('spike'),
            'flatline':     cur.get('flatline'),
        },
        'weeks': core_weeks,
    })

print(f'  {len(dqs_rows):,} DQS rows assembled')

# ── Pre-computed aggregates (all 230 weeks) ───────────────────────────
print('Pre-computing aggregates over all weeks...')
# Use wq_lookup directly for speed (avoids iterating DQS_ROWS for historic weeks)
week_class_counts   = {}
week_metric_averages = {}

for wk in all_weeks:
    cls_c = {'Good': 0, 'Moderate': 0, 'Critical': 0, 'No_Data': 0}
    comp_v, down_v, spike_v, flat_v = [], [], [], []

    for sid, wk_dict in wq_lookup.items():
        wd = wk_dict.get(wk)
        if wd:
            c = wd.get('class', 'No_Data') or 'No_Data'
            cls_c[c] = cls_c.get(c, 0) + 1
        else:
            cls_c['No_Data'] += 1

        dd = diag_lookup.get(sid, {}).get(wk, {})
        if dd.get('completeness') is not None: comp_v.append(dd['completeness'])
        if dd.get('downtime')     is not None: down_v.append(dd['downtime'])
        if dd.get('spike')        is not None: spike_v.append(dd['spike'])
        if dd.get('flatline')     is not None: flat_v.append(dd['flatline'])

    week_class_counts[wk] = cls_c

    def _avg(lst):
        return round(sum(lst) / len(lst), 1) if lst else None

    week_metric_averages[wk] = {
        'completeness': _avg(comp_v),
        'downtime':     _avg(down_v),
        'spike':        _avg(spike_v),
        'flatline':     _avg(flat_v),
    }

# ── Filter lists ──────────────────────────────────────────────────────
service_areas = sorted({r['service_area'] for r in dqs_rows if r['service_area']})
meter_basins  = sorted({r['meter_basin']  for r in dqs_rows if r['meter_basin']})

# ── Write helpers ─────────────────────────────────────────────────────
def jc(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ':'))

def write_js(path, lines):
    Path(path).write_text('\n'.join(lines), encoding='utf-8')
    size = Path(path).stat().st_size / (1024 * 1024)
    print(f'  {Path(path).name:<22} {size:.1f} MB')

# ── data-core.js ──────────────────────────────────────────────────────
print('\nWriting output files...')
core_lines = [
    '// data-core.js — USCubed Data Quality Tracker',
    f'// Generated: {last_refresh}',
    '// DO NOT EDIT — regenerate with: python generate_data.py',
    '',
    f'window.WEEKS             = {jc(all_weeks)};',
    f'window.PIVOT_WEEKS       = {jc(pivot_week_list)};',
    f'window.CURRENT_WEEK      = {jc(current_week)};',
    f'window.LAST_REFRESH      = {jc(last_refresh)};',
    f'window.SERVICE_AREAS     = {jc(service_areas)};',
    f'window.METER_BASINS      = {jc(meter_basins)};',
    f'window.TREND_WEEKS       = {jc(all_weeks)};',
    f'window.TREND_SENSOR_COUNT= {len(dqs_rows)};',
    f'window.DQS_ROWS          = {jc(dqs_rows)};',
    f'window.SENSOR_READINGS   = {jc(readings_lookup)};',
    f'window.WEEK_CLASS_COUNTS = {jc(week_class_counts)};',
    f'window.WEEK_METRIC_AVERAGES = {jc(week_metric_averages)};',
    f'window.TREND_WEEK_COUNTS = window.WEEK_CLASS_COUNTS;',
]
write_js(HERE / 'data-core.js', core_lines)

# ── data-YRxx.js history patch files ─────────────────────────────────
# Build a name→sid lookup for patching
for yr_key in sorted(hist_by_year.keys()):
    yr_weeks = hist_by_year[yr_key]
    # hist[site_name] = {weekkey: entry, ...}
    hist = {}
    for r in dqs_rows:
        site_name = r['site_name']
        sid = site_name_to_sid.get(site_name)
        if sid is None:
            continue
        site_hist = {}
        for wk in yr_weeks:
            entry = make_week_entry(sid, wk)
            if entry:
                site_hist[wk] = entry
        if site_hist:
            hist[site_name] = site_hist

    patch_lines = [
        f'// data-{yr_key}.js — historical week patch for USCubed dashboard',
        f'// Generated: {last_refresh}  |  Weeks: {yr_weeks[0]} → {yr_weeks[-1]}',
        '// Load AFTER data-core.js to extend pivot history.',
        '(function(){',
        f'var H={jc(hist)};',
        'var idx={};window.DQS_ROWS.forEach(function(r){idx[r.site_name]=r;});',
        'Object.keys(H).forEach(function(n){if(idx[n])Object.assign(idx[n].weeks,H[n]);});',
        '})();',
    ]
    write_js(HERE / f'data-{yr_key}.js', patch_lines)

print(f'\nDone.')
print(f'  {len(dqs_rows):,} sensors  |  {len(all_weeks)} weeks total  |  core has last {CORE_WEEKS}')
print(f'  {len(readings_lookup):,} sites with readings  |  {len(service_areas)} service areas  |  {len(meter_basins)} basins')
print(f'\nAdd to index.html after data-core.js (optional deeper pivot history):')
for yr_key in sorted(hist_by_year.keys(), reverse=True):
    print(f'  <script src="data-{yr_key}.js"></script>')
