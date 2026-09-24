"""Generate data.js for the ADS static HTML dashboard."""
import glob as _glob, json, pathlib, re
import pandas as pd
import numpy as np

ROOT = pathlib.Path(".")
OUT  = ROOT / "data.js"

print("Reading CSVs...")
dqs    = pd.read_csv(r"E:\processed\data_quaility_checker\dqs_ads_output\A_LONG_YRyyW_AllADSsites.csv")
detail = pd.read_csv(r"E:\processed\data_quaility_checker\dqs_ads_output\Detail_DQS_Components_AllADSsites.csv")

print("Reading parquets...")
_meta_files = sorted(_glob.glob(r"E:\processed\api_vendors\ads\wwip_api_ads_site_metadata\*.parquet"))
_ads_files  = sorted(_glob.glob(r"E:\processed\api_vendors\ads\wwip_api_ads\*.parquet"))
if not _meta_files: raise FileNotFoundError("No site_metadata parquets found on E: drive")
if not _ads_files:  raise FileNotFoundError("No wwip_api_ads parquets found on E: drive")
meta    = pd.concat([pd.read_parquet(f) for f in _meta_files])
ads_raw = pd.concat([pd.read_parquet(f) for f in _ads_files])

# Report-level filter: exclude decommissioned sensors (status != 0)
meta = meta[meta['status'] == 0].copy()
print(f"  {len(meta)} active sensors after status==0 filter")

print("Reading Manholes...")
mh = pd.read_csv(r"E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv", low_memory=False)
mh_idx = (mh[['MH_NUMBER','SERVICE_AR','METERBASIN','LONGITUDE','LATITUDE']]
          .dropna(subset=['MH_NUMBER'])
          .drop_duplicates('MH_NUMBER')
          .set_index('MH_NUMBER'))

# ── Exclusions (page-level filter) ─────────────────────────────────────────
EXCLUDE = {'WD102042', None}
dqs    = dqs[~dqs['site_name'].isin(EXCLUDE)].copy()
detail = detail[~detail['site_name'].isin(EXCLUDE)].copy()

# ── Week ordering ──────────────────────────────────────────────────────────
def week_sort_key(w):
    m = re.match(r'YR(\d+)W(\d+)', w)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

def reading_file_name(site):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1F]+', '_', str(site))
    name = re.sub(r'\s+', '_', name).strip('._ ')
    return (name or 'sensor')[:180] + '.js'

EXCLUDE_WEEKS = {'YR26W13'}
WEEKS = [w for w in sorted(dqs['WeekKey'].dropna().unique(), key=week_sort_key)
         if w not in EXCLUDE_WEEKS]
TREND_WEEKS = [w for w in WEEKS if 'YR25' in w or 'YR26' in w]  # matches PBI WeekKey filter
latest_data_ts = pd.to_datetime(ads_raw['datetime'].max())
latest_partial_week = f"YR{str(latest_data_ts.isocalendar().year)[-2:]}W{latest_data_ts.isocalendar().week:02d}"
if len(WEEKS) > 1 and WEEKS[-1] == latest_partial_week:
    CURRENT_WEEK = WEEKS[-2]  # default to the last complete week, not the in-progress week
else:
    CURRENT_WEEK = WEEKS[-1]
print(f"Weeks: {WEEKS[0]} to {WEEKS[-1]}  ({len(WEEKS)} weeks)")

# ── Site metadata ──────────────────────────────────────────────────────────
meta = meta.drop_duplicates('site_name').set_index('site_name')

# ── Detail lookup: site → week → metrics ──────────────────────────────────
detail_lookup = {}
for _, row in detail.iterrows():
    s = row['site_name']
    w = row.get('PeriodKey') or row.get('weekkey')
    if pd.isna(s) or pd.isna(w):
        continue
    detail_lookup.setdefault(s, {})[w] = {
        'flatline':     round(float(row['flatline_pct']), 2)   if pd.notna(row.get('flatline_pct'))   else None,
        'spike':        round(float(row['spike_pct']), 2)      if pd.notna(row.get('spike_pct'))      else None,
        'completeness': round(float(row['data_completeness'] if 'data_completeness' in row else row.get('uptime_10m_pct', 0)), 2),
        'downtime':     round(float(row['data_downtime']), 2)  if pd.notna(row.get('data_downtime'))  else None,
        'week_class':   str(row['WeekClass'])                  if pd.notna(row.get('WeekClass'))      else 'No_Data',
    }

# current week class per site (Current_Week_Class column)
current_class = (detail[['site_name','Current_Week_Class']]
                 .dropna()
                 .drop_duplicates('site_name')
                 .set_index('site_name')['Current_Week_Class']
                 .to_dict())

# ── DQS pivot per site ─────────────────────────────────────────────────────
dqs_lookup = {}
for _, row in dqs.iterrows():
    s = row['site_name']
    w = row['WeekKey']
    dqs_lookup.setdefault(s, {})[w] = {
        'dqs':   round(float(row['DQS']), 1) if pd.notna(row['DQS']) else None,
        'class': str(row['Class']) if pd.notna(row['Class']) else 'No_Data',
    }

# ── Build DQS_ROWS ─────────────────────────────────────────────────────────
print("Building DQS_ROWS...")
all_sites = sorted(set(dqs['site_name'].dropna()) - EXCLUDE)
DQS_ROWS = []
for site in all_sites:
    m_row = meta.loc[site] if site in meta.index else None
    mh_row = mh_idx.loc[site] if site in mh_idx.index else None

    lat = float(mh_row['LATITUDE'])  if mh_row is not None and pd.notna(mh_row.get('LATITUDE'))  else None
    lon = float(mh_row['LONGITUDE']) if mh_row is not None and pd.notna(mh_row.get('LONGITUDE')) else None
    depth = float(m_row['manhole_depth']) if m_row is not None and pd.notna(m_row.get('manhole_depth')) else None
    install = str(m_row['install_date']) if m_row is not None and pd.notna(m_row.get('install_date')) else None

    svc   = str(mh_row['SERVICE_AR'])  if mh_row is not None and pd.notna(mh_row.get('SERVICE_AR'))  else ''
    basin = str(mh_row['METERBASIN'])  if mh_row is not None and pd.notna(mh_row.get('METERBASIN'))  else ''

    dqs_wks    = dqs_lookup.get(site, {})
    detail_wks = detail_lookup.get(site, {})
    cur_dqs_entry = dqs_wks.get(CURRENT_WEEK, {})
    cur_detail    = detail_wks.get(CURRENT_WEEK, {})

    # Merge DQS + detail metrics into a single weeks dict
    all_week_keys = [
        wk for wk in sorted(set(list(dqs_wks.keys()) + list(detail_wks.keys())), key=week_sort_key)
        if wk not in EXCLUDE_WEEKS
    ]
    weeks_data = {}
    for wk in all_week_keys:
        dq = dqs_wks.get(wk, {})
        dt = detail_wks.get(wk, {})
        weeks_data[wk] = {
            'dqs':          dq.get('dqs'),
            'class':        dq.get('class') or dt.get('week_class', 'No_Data'),
            'completeness': dt.get('completeness'),
            'downtime':     dt.get('downtime'),
            'spike':        dt.get('spike'),
            'flatline':     dt.get('flatline'),
        }

    DQS_ROWS.append({
        'site_name':    site,
        'reading_file': reading_file_name(site),
        'service_area': svc,
        'meter_basin':  basin,
        'install_date': install,
        'lat': lat, 'lon': lon,
        'manhole_depth': depth,
        'current_class': current_class.get(site, cur_dqs_entry.get('class', 'No_Data')),
        'current_dqs':   cur_dqs_entry.get('dqs'),
        'current': {
            'completeness': cur_detail.get('completeness'),
            'downtime':     cur_detail.get('downtime'),
            'spike':        cur_detail.get('spike'),
            'flatline':     cur_detail.get('flatline'),
        },
        'weeks': weeks_data,
    })

print(f"  {len(DQS_ROWS)} sensor rows built")

# ── Sensor readings (LRDEPTH, 15-minute resample) ─────────────────────────
print("Processing sensor readings (LRDEPTH, 15-minute resample)...")
ads = ads_raw[ads_raw['data_type'] == 'LRDEPTH'].copy()
ads['datetime'] = pd.to_datetime(ads['datetime'])
ads = ads.set_index('datetime').sort_index()

SENSOR_READINGS = {}
for site in all_sites:
    s_df = ads[ads['site_name'] == site][['level']].copy()
    if s_df.empty:
        SENSOR_READINGS[site] = []
        continue
    resampled = s_df['level'].resample('15min').mean().dropna()
    # [ts_ms, level_rounded]
    SENSOR_READINGS[site] = [
        [int(ts.timestamp() * 1000), round(float(v), 2)]
        for ts, v in resampled.items()
    ]

total_pts = sum(len(v) for v in SENSOR_READINGS.values())
print(f"  {total_pts:,} total data points across {len(SENSOR_READINGS)} sites")

print("Writing per-sensor readings files...")
readings_dir = ROOT / "readings"
readings_dir.mkdir(exist_ok=True)
for row in DQS_ROWS:
    site = row['site_name']
    points = SENSOR_READINGS.get(site, [])
    content = f'window.SENSOR_READINGS[{json.dumps(site)}]={json.dumps(points, separators=(",",":"))};'
    (readings_dir / row['reading_file']).write_text(content, encoding='utf-8')
print(f"  {len(DQS_ROWS)} files written to readings/")

# ── Filter option lists ────────────────────────────────────────────────────
SERVICE_AREAS = sorted(set(r['service_area'] for r in DQS_ROWS if r['service_area']))
METER_BASINS  = sorted(set(r['meter_basin']  for r in DQS_ROWS if r['meter_basin']))

# Last refresh: most recent datetime in ads data
LAST_REFRESH = str(ads_raw['datetime'].max())[:16]

# ── Write data.js ──────────────────────────────────────────────────────────
print("Writing data.js...")
js = [
    "'use strict';",
    f"// Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}",
    f"window.WEEKS = {json.dumps(WEEKS)};",
    f"window.TREND_WEEKS = {json.dumps(TREND_WEEKS)};",
    f"window.CURRENT_WEEK = {json.dumps(CURRENT_WEEK)};",
    f"window.LAST_REFRESH = {json.dumps(LAST_REFRESH)};",
    f"window.SERVICE_AREAS = {json.dumps(SERVICE_AREAS)};",
    f"window.METER_BASINS = {json.dumps(METER_BASINS)};",
    f"window.DQS_ROWS = {json.dumps(DQS_ROWS, separators=(',',':'))};",
    "window.SENSOR_READINGS = {};",
]
OUT.write_text('\n'.join(js), encoding='utf-8')
size_kb = OUT.stat().st_size / 1024
print(f"data.js written — {size_kb:.0f} KB")
