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

import json, glob, os, math, re
from datetime import datetime, date
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent

# ── E: drive paths ────────────────────────────────────────────────────
P_MAINT_NEW = r'E:\landing\uscubed\maintenance\new_maintenance.csv'   # authoritative site metadata
P_WQ     = r'E:\processed\data_quaility_checker\dqr_us_cubed_weekly_quality'
P_DIAG   = r'E:\processed\data_quaility_checker\dqr_us_cubed_detailed_diagnostics'
P_MAINT  = r'E:\processed\data_quaility_checker\dqr_us_cubed_maintenance_schedule'
P_READ   = r'E:\processed\api_vendors\uscubed\wwip_uscubed_api_and_historical'
P_MH     = r'E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv'

CORE_WEEKS     = 26   # weeks kept per site in data-core.js
PIVOT_WEEKS    = None  # pivot table column count; None = full history (source PBI's TopN=104 filter dropped per user request)
READINGS_WEEKS = None  # None = all available history; per-sensor files, lazy-loaded on click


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


def _coord(v):
    try:
        f = float(v)
        return round(f, 6) if not math.isnan(f) else None
    except (TypeError, ValueError):
        return None


def normalize_site_name(name):
    """Strip -digits suffix and uppercase. 'II066017-592357' -> 'II066017', 'ib010' -> 'IB010'."""
    if not isinstance(name, str):
        return name
    n = re.sub(r'-\d+$', '', name.strip())
    return n.upper()


# ─────────────────────────────────────────────────────────────────────
print('Loading source tables...')
nm     = pd.read_csv(P_MAINT_NEW)
wq     = read_parquet_folder(P_WQ)
diag   = read_parquet_folder(P_DIAG)
maint  = read_parquet_folder(P_MAINT)
reads  = read_parquet_folder(P_READ)
mh     = pd.read_csv(P_MH, encoding='cp1252', encoding_errors='replace', low_memory=False,
                     usecols=['MH_NUMBER', 'SERVICE_AR', 'METERBASIN', 'LONGITUDE', 'LATITUDE'])

# Normalize site names across all tables
wq['site_name_norm']    = wq['site_name'].apply(normalize_site_name)
reads['site_name_norm'] = reads['site_name'].apply(normalize_site_name)
nm['site_name_norm']    = nm['siteName'].apply(normalize_site_name)
mh['site_name_norm']    = mh['MH_NUMBER'].apply(normalize_site_name)

print(f'  new_maintenance: {len(nm):,} rows | {nm["site_name_norm"].nunique():,} sites')
print(f'  wq:    {len(wq):,} rows | {wq["site_id"].nunique():,} sites | {wq["weekkey"].nunique()} weeks')
print(f'  diag:  {len(diag):,} rows')
print(f'  maint: {len(maint):,} rows')
print(f'  reads: {len(reads):,} rows')
print(f'  mh:    {len(mh):,} rows')

# ── Week list ─────────────────────────────────────────────────────────
all_weeks = sorted(wq['weekkey'].dropna().unique().tolist())

# Last-complete-week guard: step back if most recent week == current ISO week
_today      = date.today().isocalendar()
_cur_iso_wk = f'YR{str(_today.year)[2:]}W{_today.week:02d}'
if all_weeks and all_weeks[-1] == _cur_iso_wk:
    current_week = all_weeks[-2]
    print(f'  Note: {all_weeks[-1]} is in-progress — using {current_week} as CURRENT_WEEK')
else:
    current_week = all_weeks[-1]

core_week_set   = set(all_weeks[-CORE_WEEKS:])
pivot_week_list = all_weeks if PIVOT_WEEKS is None else all_weeks[-PIVOT_WEEKS:]
last_refresh    = datetime.now().strftime('%Y-%m-%d %H:%M')

# Group weeks outside core by ISO-year prefix (YR21, YR22, ...)
hist_by_year = {}
for wk in all_weeks:
    if wk not in core_week_set:
        yr = wk[:4]
        hist_by_year.setdefault(yr, []).append(wk)

print(f'\nAll weeks: {all_weeks[0]} -> {all_weeks[-1]} ({len(all_weeks)} total)')
print(f'Core weeks: last {CORE_WEEKS} ({all_weeks[-CORE_WEEKS]} -> {all_weeks[-1]})')
print(f'CURRENT_WEEK: {current_week}')
print(f'History files to write: {sorted(hist_by_year.keys())}')

# ── Site roster: site_id -> normalized name (from WQ data) ────────────
_wq_id_norm = (wq[['site_id', 'site_name_norm']]
               .drop_duplicates('site_id')
               .copy())
_wq_id_norm['_sid'] = pd.to_numeric(_wq_id_norm['site_id'], errors='coerce')
_wq_id_norm = _wq_id_norm.dropna(subset=['_sid'])
sid_to_norm = dict(zip(_wq_id_norm['_sid'].astype(int), _wq_id_norm['site_name_norm']))

# ── new_maintenance lookup (normalized name -> metadata) ──────────────
nm_dedup = nm.drop_duplicates('site_name_norm').set_index('site_name_norm')

# ── Manholes lookup (normalized name -> svc/basin + GIS coords) ───────
mh_dedup = mh.drop_duplicates('site_name_norm').set_index('site_name_norm')

# ── Maintenance set ───────────────────────────────────────────────────
maint_set = set(zip(maint['site_id'].astype(str), maint['weekkey'].astype(str)))

# ── Weekly quality lookup (by site_id) ───────────────────────────────
print('\nBuilding weekly quality lookup...')
wq2 = wq[['site_id', 'weekkey', 'dqs', 'class']].copy().rename(columns={'class': 'dqs_class'})
wq2['dqs'] = pd.to_numeric(wq2['dqs'], errors='coerce')
wq_lookup = {}
for row in wq2.itertuples(index=False):
    try:
        sid = int(float(row.site_id))
    except (TypeError, ValueError):
        continue
    wq_lookup.setdefault(sid, {})[row.weekkey] = {
        'dqs':   _r(row.dqs),
        'class': row.dqs_class or 'No_Data',
    }

# ── Diagnostics lookup (by site_id) ──────────────────────────────────
print('Building diagnostics lookup...')
diag2 = (diag[['site_id', 'weekkey', 'data_completeness', 'data_downtime', 'spike_pct', 'flatline_pct']]
         .copy())
for c in ['data_completeness', 'data_downtime', 'spike_pct', 'flatline_pct']:
    diag2[c] = pd.to_numeric(diag2[c], errors='coerce')
diag_agg = diag2.groupby(['site_id', 'weekkey'], as_index=False).mean(numeric_only=True)
diag_lookup = {}
for row in diag_agg.itertuples(index=False):
    try:
        sid = int(float(row.site_id))
    except (TypeError, ValueError):
        continue
    diag_lookup.setdefault(sid, {})[row.weekkey] = {
        'completeness': _r(row.data_completeness),
        'downtime':     _r(row.data_downtime),
        'spike':        _r(row.spike_pct),
        'flatline':     _r(row.flatline_pct),
    }

# ── Sensor readings (raw resolution, per-sensor lazy-load files) ──────
print('Building sensor readings (full history, raw resolution, per-sensor files)...')
reads['datetime'] = pd.to_datetime(reads['datetime'])
reads_recent = reads.dropna(subset=['level']).copy()
reads_recent['ts'] = reads_recent['datetime'].astype('int64') // 10**6

readings_by_site = {}
for (norm_name,), grp in reads_recent.groupby(['site_name_norm']):
    grp_sorted = grp.sort_values('ts')
    readings_by_site[norm_name] = [[int(r.ts), round(float(r.level), 2)]
                                    for r in grp_sorted.itertuples(index=False)]
print(f'  {len(readings_by_site):,} sites with readings (full history)')

# Write per-sensor files — loaded on demand when user clicks a sensor row
readings_dir = HERE / 'readings'
readings_dir.mkdir(exist_ok=True)
for norm_name, points in readings_by_site.items():
    content = (f'window.SENSOR_READINGS[{json.dumps(norm_name)}]='
               f'{json.dumps(points, separators=(",", ":"))};')
    (readings_dir / f'{norm_name}.js').write_text(content, encoding='utf-8')
print(f'  {len(readings_by_site)} files written to readings/')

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

for sid in sorted(active_site_ids):
    norm_name = sid_to_norm.get(sid)
    if norm_name is None:
        continue

    # Metadata from new_maintenance
    nm_row = nm_dedup.loc[norm_name] if norm_name in nm_dedup.index else None

    # GIS from manholes (preferred for lat/lon)
    mh_row = mh_dedup.loc[norm_name] if norm_name in mh_dedup.index else None

    # Coordinates: prefer GIS, fallback to new_maintenance
    gis_lat = _coord(mh_row['LATITUDE'])  if mh_row is not None and pd.notna(mh_row.get('LATITUDE'))  else None
    gis_lon = _coord(mh_row['LONGITUDE']) if mh_row is not None and pd.notna(mh_row.get('LONGITUDE')) else None
    nm_lat  = _coord(nm_row['latitude'])  if nm_row is not None else None
    nm_lon  = _coord(nm_row['longitude']) if nm_row is not None else None
    lat = gis_lat if gis_lat is not None else nm_lat
    lon = gis_lon if gis_lon is not None else nm_lon
    depth = _r(nm_row['manholeDepth']) if nm_row is not None else None

    svc = str(mh_row['SERVICE_AR']) if mh_row is not None else ''
    bsn = str(mh_row['METERBASIN']) if mh_row is not None else ''
    svc = '' if svc in ('nan', 'None') else svc
    bsn = '' if bsn in ('nan', 'None') else bsn

    # Core weeks only
    core_weeks = {}
    for wk in all_weeks[-CORE_WEEKS:]:
        entry = make_week_entry(sid, wk)
        if entry:
            core_weeks[wk] = entry

    if not core_weeks:
        continue

    site_name_to_sid[norm_name] = sid
    cur = core_weeks.get(current_week, {})
    dqs_rows.append({
        'site_name':     norm_name,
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

# Validation: report sites with no entry in new_maintenance
unmatched = [r['site_name'] for r in dqs_rows if r['site_name'] not in nm_dedup.index]
if unmatched:
    print(f'  WARNING: {len(unmatched)} sites not in new_maintenance (no lat/lon/depth from NM):')
    for n in sorted(unmatched)[:20]:
        print(f'    {n}')
    if len(unmatched) > 20:
        print(f'    ... and {len(unmatched)-20} more')

# ── Pre-computed aggregates (all weeks) ───────────────────────────────
print('Pre-computing aggregates over all weeks...')
week_class_counts    = {}
week_metric_averages = {}
_n_sensors = len(wq_lookup)  # full deployed population — same denominator for every week

for wk in all_weeks:
    cls_c = {'Good': 0, 'Moderate': 0, 'Critical': 0, 'No_Data': 0}
    comp_sum = down_sum = spike_sum = flat_sum = 0.0

    for sid, wk_dict in wq_lookup.items():
        wd = wk_dict.get(wk)
        if wd:
            c = wd.get('class', 'No_Data') or 'No_Data'
            cls_c[c] = cls_c.get(c, 0) + 1
        else:
            cls_c['No_Data'] += 1

        dd = diag_lookup.get(sid, {}).get(wk, {})
        comp_sum  += dd['completeness'] if dd.get('completeness') is not None else 0.0
        down_sum  += dd['downtime']     if dd.get('downtime')     is not None else 0.0
        spike_sum += dd['spike']        if dd.get('spike')        is not None else 0.0
        flat_sum  += dd['flatline']     if dd.get('flatline')     is not None else 0.0

    week_class_counts[wk] = cls_c

    def _fleet_avg(s):
        return round(s / _n_sensors, 1) if _n_sensors else None

    week_metric_averages[wk] = {
        'completeness': _fleet_avg(comp_sum),
        'downtime':     _fleet_avg(down_sum),
        'spike':        _fleet_avg(spike_sum),
        'flatline':     _fleet_avg(flat_sum),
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
    '// data-core.js -- USCubed Data Quality Tracker',
    f'// Generated: {last_refresh}',
    '// DO NOT EDIT -- regenerate with: python generate_data.py',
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
    'window.SENSOR_READINGS   = {};',
    f'window.WEEK_CLASS_COUNTS = {jc(week_class_counts)};',
    f'window.WEEK_METRIC_AVERAGES = {jc(week_metric_averages)};',
    f'window.TREND_WEEK_COUNTS = window.WEEK_CLASS_COUNTS;',
]
write_js(HERE / 'data-core.js', core_lines)

# ── data-YRxx.js history patch files ─────────────────────────────────
for yr_key in sorted(hist_by_year.keys()):
    yr_weeks = hist_by_year[yr_key]
    hist = {}
    for r in dqs_rows:
        norm_name = r['site_name']
        sid = site_name_to_sid.get(norm_name)
        if sid is None:
            continue
        site_hist = {}
        for wk in yr_weeks:
            entry = make_week_entry(sid, wk)
            if entry:
                site_hist[wk] = entry
        if site_hist:
            hist[norm_name] = site_hist

    patch_lines = [
        f'// data-{yr_key}.js -- historical week patch for USCubed dashboard',
        f'// Generated: {last_refresh}  |  Weeks: {yr_weeks[0]} -> {yr_weeks[-1]}',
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
print(f'  {len(readings_by_site):,} sites with readings  |  {len(service_areas)} service areas  |  {len(meter_basins)} basins')
print(f'\nAdd to index.html after data-core.js (optional deeper pivot history):')
for yr_key in sorted(hist_by_year.keys(), reverse=True):
    print(f'  <script src="data-{yr_key}.js"></script>')
