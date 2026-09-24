"""Generate data.js for the SmartCover static HTML dashboard."""
import json
import pathlib
import re

import numpy as np
import pandas as pd


ROOT = pathlib.Path(".")
OUT = ROOT / "data.js"

DQS_PATH = pathlib.Path(r"E:\processed\data_quaility_checker\dqs_smartcover_output\A_LONG_YRyyW_AllSCsites.csv")
DETAIL_PATH = pathlib.Path(r"E:\processed\data_quaility_checker\dqs_smartcover_output\Detail_DQS_Components_AllSCsites.csv")
READINGS_DIR = pathlib.Path(r"E:\processed\api_vendors\smartcover\wwip_api_smartcover")
META_DIR = pathlib.Path(r"E:\processed\api_vendors\smartcover\wwip_api_smartcover_site_metadata")
MANHOLES_PATH = pathlib.Path(r"E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv")


def clean_class(value):
    if pd.isna(value):
        return "No_Data"
    text = str(value).strip()
    aliases = {
        "No Data": "No_Data",
        "No_Data": "No_Data",
        "No Data (0)": "No_Data",
        "Good (>=90)": "Good",
        "Good (≥90)": "Good",
        "Moderate (75-90)": "Moderate",
        "Moderate (75–90)": "Moderate",
        "Critical (1-75)": "Critical",
        "Critical (1–75)": "Critical",
    }
    return aliases.get(text, text if text in {"Good", "Moderate", "Critical", "No_Data"} else "No_Data")


def dqs_score_class(value):
    score = safe_float(value)
    if score is None or score <= 0:
        return "No_Data"
    if score >= 90:
        return "Good"
    if score >= 75:
        return "Moderate"
    return "Critical"


def week_sort_key(value):
    match = re.match(r"YR(\d+)W(\d+)", str(value))
    return (int(match.group(1)), int(match.group(2))) if match else (0, 0)


def safe_float(value, digits=None):
    if pd.isna(value):
        return None
    number = float(value)
    if not np.isfinite(number):
        return None
    return round(number, digits) if digits is not None else number


def safe_text(value):
    return "" if pd.isna(value) else str(value)


EXCLUDE_SITE_IDS = {"33130"}  # MH_IB008237 (Temp Removal)

print("Reading DQS CSVs...")
dqs = pd.read_csv(DQS_PATH)
detail = pd.read_csv(DETAIL_PATH)
dqs    = dqs[~dqs["site_id"].astype(str).isin(EXCLUDE_SITE_IDS)]
detail = detail[~detail["site_id"].astype(str).isin(EXCLUDE_SITE_IDS)]

print("Reading SmartCover metadata parquet files...")
meta_files = sorted(META_DIR.glob("*.parquet"))
meta = pd.concat([pd.read_parquet(path) for path in meta_files], ignore_index=True)

print("Reading Manholes lookup...")
mh = pd.read_csv(
    MANHOLES_PATH,
    usecols=["MH_NUMBER", "SERVICE_AR", "METERBASIN", "LONGITUDE", "LATITUDE"],
    low_memory=False,
)
mh["MH_NUMBER"] = mh["MH_NUMBER"].astype(str)
mh_idx = (
    mh[["MH_NUMBER", "SERVICE_AR", "METERBASIN", "LONGITUDE", "LATITUDE"]]
    .dropna(subset=["MH_NUMBER"])
    .drop_duplicates("MH_NUMBER")
    .set_index("MH_NUMBER")
)

print("Preparing week and site lookups...")
# 21 sensors have DQS data but no site_name (all are LM_* level meters).
# Use the description suffix from metadata (e.g. "LM_WD111051" → "WD111051") so they
# appear with a meaningful label; fall back to str(site_id) if no description exists.
_meta_desc = (
    meta.dropna(subset=["description"])
    .drop_duplicates("site_name")[["site_name", "description"]]
    .assign(site_name=lambda df: df["site_name"].astype(str))
    .set_index("site_name")["description"]
)

def _fill_site_name(sid):
    sid_str = str(int(sid))
    desc = _meta_desc.get(sid_str)
    if desc and str(desc).startswith(("MH_", "LM_")):
        return str(desc).split("_", 1)[1]
    if desc and str(desc).strip():
        return str(desc).strip()
    return sid_str

_mask = dqs["site_name"].isna() & dqs["site_id"].notna()
dqs.loc[_mask, "site_name"] = dqs.loc[_mask, "site_id"].map(_fill_site_name)
dqs["Class"] = dqs["Class"].map(clean_class)
dqs["DQS_Score_Class"] = dqs["DQS"].map(dqs_score_class)
_dmask = detail["site_name"].isna() & detail["site_id"].notna()
detail.loc[_dmask, "site_name"] = detail.loc[_dmask, "site_id"].map(_fill_site_name)
detail["WeekClass"] = detail["WeekClass"].map(clean_class)
detail["Current_Week_Class"] = detail["Current_Week_Class"].map(clean_class)

WEEKS = sorted(dqs["WeekKey"].dropna().astype(str).unique(), key=week_sort_key)
_now = pd.Timestamp.now()
_iso = _now.isocalendar()
_partial_week = f"YR{str(_iso.year)[-2:]}W{_iso.week:02d}"
if len(WEEKS) > 1 and WEEKS[-1] == _partial_week:
    CURRENT_WEEK = WEEKS[-2]
else:
    CURRENT_WEEK = WEEKS[-1]
print(f"Weeks: {WEEKS[0]} to {WEEKS[-1]} ({len(WEEKS)} weeks)")

TREND_WEEKS = [week for week in WEEKS if ("YR25" in week or "YR26" in week) and week != "YR26W15"]
TREND_WEEK_COUNTS = {}
for week in TREND_WEEKS:
    counts = {"Good": 0, "Moderate": 0, "Critical": 0, "No_Data": 0}
    week_rows = dqs[dqs["WeekKey"].astype(str) == week]
    for cls, count in week_rows["Class"].map(clean_class).value_counts().items():
        if cls in counts:
            counts[cls] = int(count)
    TREND_WEEK_COUNTS[week] = counts
TREND_SENSOR_COUNT = int(dqs["site_id"].nunique())
print(f"Trend weeks: {TREND_WEEKS[0]} to {TREND_WEEKS[-1]} ({len(TREND_WEEKS)} weeks)")

# Raw Class counts by WeekKey for the Detail "Current Week" cards. These cards
# are based on A_LONG_YRyyW_AllSCsites[Class], not the calculated trend class.
WEEK_CLASS_COUNTS = {}
for week in WEEKS:
    counts = {"Good": 0, "Moderate": 0, "Critical": 0, "No_Data": 0}
    week_rows = dqs[dqs["WeekKey"].astype(str) == week]
    for cls, count in week_rows["Class"].value_counts().items():
        counts[clean_class(cls)] = int(count)
    WEEK_CLASS_COUNTS[week] = counts

_comp_col_sc = "data_completeness" if "data_completeness" in detail.columns else "uptime_10m_pct"

def _sc_fleet_avg(series):
    # Divide by full deployed population so missing sensors count as 0,
    # matching how the fleet dashboard computes vendor uptime averages.
    if not TREND_SENSOR_COUNT:
        return None
    s = pd.to_numeric(series, errors="coerce").fillna(0).sum()
    return safe_float(s / TREND_SENSOR_COUNT, 2)

WEEK_METRIC_AVERAGES = {}
detail_week_source_col = "PeriodKey" if "PeriodKey" in detail.columns else "weekkey"
for week in WEEKS:
    week_rows = detail[detail[detail_week_source_col].astype(str) == week]
    WEEK_METRIC_AVERAGES[week] = {
        "completeness": _sc_fleet_avg(week_rows[_comp_col_sc]),
        "downtime":     _sc_fleet_avg(week_rows["data_downtime"]),
        "spike":        _sc_fleet_avg(week_rows["spike_pct"]),
        "flatline":     _sc_fleet_avg(week_rows["flatline_pct"]),
    }

# Pivot table shows full history (the source PBI's TopN=50 filter was dropped
# per user request); YR26W02 stays excluded (inverted saved filter, unaffected
# by the TopN change). Raw per-site readings stay windowed to the last
# READINGS_WEEKS_BACK weeks below to keep readings/*.js file sizes small —
# that window is intentionally decoupled from the pivot's now-unbounded range.
PIVOT_WEEKS = [week for week in WEEKS if week != "YR26W02"]
print(f"Pivot weeks: {PIVOT_WEEKS[0]} to {PIVOT_WEEKS[-1]} ({len(PIVOT_WEEKS)} weeks)")

READINGS_WEEKS_BACK = 50

meta["site_name"] = meta["site_name"].astype(str)
meta = meta.drop_duplicates("site_name").set_index("site_name")

detail_week_col = "PeriodKey" if "PeriodKey" in detail.columns else "weekkey"
detail_lookup = {}
for _, row in detail.iterrows():
    site = safe_text(row.get("site_name"))
    week = safe_text(row.get(detail_week_col))
    if not site or not week:
        continue
    detail_lookup.setdefault(site, {})[week] = {
        "flatline": safe_float(row.get("flatline_pct"), 2),
        "spike": safe_float(row.get("spike_pct"), 2),
        "completeness": safe_float(row.get("data_completeness", row.get("uptime_10m_pct")), 2),
        "downtime": safe_float(row.get("data_downtime"), 2),
        "week_class": clean_class(row.get("WeekClass")),
    }

current_class = (
    detail[["site_name", "Current_Week_Class"]]
    .dropna()
    .drop_duplicates("site_name")
    .set_index("site_name")["Current_Week_Class"]
    .map(clean_class)
    .to_dict()
)

dqs_lookup = {}
site_id_lookup = {}
for _, row in dqs.iterrows():
    site = safe_text(row.get("site_name"))
    week = safe_text(row.get("WeekKey"))
    if not site or not week:
        continue
    site_id_lookup[site] = safe_text(row.get("site_id"))
    dqs_lookup.setdefault(site, {})[week] = {
        "dqs": safe_float(row.get("DQS"), 1),
        "class": clean_class(row.get("Class")),
    }

print("Building dashboard sensor rows...")
all_sites = sorted(dqs["site_name"].dropna().astype(str).unique())
DQS_ROWS = []
missing_geo = 0
missing_mh = 0

for site in all_sites:
    site_id = site_id_lookup.get(site, "")
    m_row = meta.loc[site_id] if site_id in meta.index else None

    mh_number = site
    if m_row is not None and pd.notna(m_row.get("description")):
        desc = str(m_row.get("description"))
        if desc.startswith(("MH_", "LM_")):
            mh_number = desc.split("_", 1)[1]

    mh_row = None
    if site in mh_idx.index:
        mh_row = mh_idx.loc[site]
    elif mh_number in mh_idx.index:
        mh_row = mh_idx.loc[mh_number]

    if mh_row is not None:
        lat = safe_float(mh_row.get("LATITUDE"))
        lon = safe_float(mh_row.get("LONGITUDE"))
    elif m_row is not None:
        lat = safe_float(m_row.get("latitude"))
        lon = safe_float(m_row.get("longitude"))
    else:
        lat = None
        lon = None
    depth = safe_float(m_row.get("manhole_depth")) if m_row is not None else None
    install = safe_text(m_row.get("install_date")) if m_row is not None else None

    if lat is None or lon is None:
        missing_geo += 1
    if mh_row is None:
        missing_mh += 1

    svc = safe_text(mh_row.get("SERVICE_AR")) if mh_row is not None else ""
    basin = safe_text(mh_row.get("METERBASIN")) if mh_row is not None else ""

    dqs_wks = dqs_lookup.get(site, {})
    detail_wks = detail_lookup.get(site, {})
    cur_dqs_entry = dqs_wks.get(CURRENT_WEEK, {})
    cur_detail = detail_wks.get(CURRENT_WEEK, {})

    all_week_keys = sorted(set(dqs_wks) | set(detail_wks), key=week_sort_key)
    weeks_data = {}
    for week in all_week_keys:
        dq = dqs_wks.get(week, {})
        dt = detail_wks.get(week, {})
        weeks_data[week] = {
            "dqs": dq.get("dqs"),
            "class": dq.get("class") or dt.get("week_class", "No_Data"),
            "completeness": dt.get("completeness"),
            "downtime": dt.get("downtime"),
            "spike": dt.get("spike"),
            "flatline": dt.get("flatline"),
        }

    DQS_ROWS.append(
        {
            "site_id": site_id,
            "site_name": site,
            "mh_number": mh_number,
            "service_area": svc,
            "meter_basin": basin,
            "install_date": install,
            "lat": lat,
            "lon": lon,
            "manhole_depth": depth,
            "current_class": current_class.get(site, cur_dqs_entry.get("class", "No_Data")),
            "current_dqs": cur_dqs_entry.get("dqs"),
            "current": {
                "completeness": cur_detail.get("completeness"),
                "downtime": cur_detail.get("downtime"),
                "spike": cur_detail.get("spike"),
                "flatline": cur_detail.get("flatline"),
            },
            "weeks": weeks_data,
        }
    )

print(f"  {len(DQS_ROWS)} sensor rows built")
print(f"  missing geo rows: {missing_geo}")
print(f"  missing manhole service/basin rows: {missing_mh}")

print(f"Processing SmartCover sensor readings (raw resolution, last {READINGS_WEEKS_BACK} weeks)...")
site_id_to_name = {row["site_id"]: row["site_name"] for row in DQS_ROWS if row["site_id"]}
wanted_site_ids = set(site_id_to_name)
SENSOR_READINGS = {row["site_name"]: [] for row in DQS_ROWS}
max_datetime = None

# Only keep readings that fall within the last READINGS_WEEKS_BACK weeks to control file size
def _week_start(wk):
    m = re.match(r"YR(\d+)W(\d+)", wk)
    if not m:
        return None
    year, week = 2000 + int(m.group(1)), int(m.group(2))
    jan4 = pd.Timestamp(year, 1, 4)
    monday1 = jan4 - pd.Timedelta(days=(jan4.dayofweek))
    return monday1 + pd.Timedelta(weeks=week - 1)

_readings_weeks = WEEKS[-READINGS_WEEKS_BACK:]
_pivot_start = _week_start(_readings_weeks[0])
_pivot_end   = _week_start(_readings_weeks[-1]) + pd.Timedelta(weeks=1)

for path in sorted(READINGS_DIR.glob("*.parquet")):
    print(f"  {path.name}")
    readings = pd.read_parquet(path, columns=["site_id", "datetime", "level"])
    readings["site_id"] = readings["site_id"].astype(str)
    readings = readings[readings["site_id"].isin(wanted_site_ids)].copy()
    if readings.empty:
        continue
    readings["datetime"] = pd.to_datetime(readings["datetime"])
    readings = readings[(readings["datetime"] >= _pivot_start) & (readings["datetime"] < _pivot_end)]
    if readings.empty:
        continue
    file_max = readings["datetime"].max()
    if pd.notna(file_max):
        max_datetime = file_max if max_datetime is None else max(max_datetime, file_max)

    readings = readings.dropna(subset=["level"]).sort_values("datetime")
    ts_ms = (readings["datetime"].astype(np.int64) // 10 ** 6)
    for site_id, grp in readings.assign(ts_ms=ts_ms).groupby("site_id"):
        site = site_id_to_name.get(str(site_id))
        if not site:
            continue
        SENSOR_READINGS[site].extend(
            [int(t), round(float(v), 2)] for t, v in zip(grp["ts_ms"], grp["level"])
        )

for site, points in SENSOR_READINGS.items():
    points.sort(key=lambda item: item[0])

total_points = sum(len(points) for points in SENSOR_READINGS.values())
print(f"  {total_points:,} total resampled points across {len(SENSOR_READINGS)} sites")

SERVICE_AREAS = sorted({row["service_area"] for row in DQS_ROWS if row["service_area"]})
METER_BASINS = sorted({row["meter_basin"] for row in DQS_ROWS if row["meter_basin"]})
LAST_REFRESH = str(max_datetime if max_datetime is not None else pd.Timestamp.now())[:16]

print("Writing data.js...")
payload = [
    "'use strict';",
    f"// Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}",
    f"window.WEEKS = {json.dumps(WEEKS)};",
    f"window.CURRENT_WEEK = {json.dumps(CURRENT_WEEK)};",
    f"window.LAST_REFRESH = {json.dumps(LAST_REFRESH)};",
    f"window.SERVICE_AREAS = {json.dumps(SERVICE_AREAS)};",
    f"window.METER_BASINS = {json.dumps(METER_BASINS)};",
    f"window.TREND_WEEKS = {json.dumps(TREND_WEEKS)};",
    f"window.TREND_WEEK_COUNTS = {json.dumps(TREND_WEEK_COUNTS, separators=(',', ':'))};",
    f"window.TREND_SENSOR_COUNT = {json.dumps(TREND_SENSOR_COUNT)};",
    f"window.WEEK_CLASS_COUNTS = {json.dumps(WEEK_CLASS_COUNTS, separators=(',', ':'))};",
    f"window.WEEK_METRIC_AVERAGES = {json.dumps(WEEK_METRIC_AVERAGES, separators=(',', ':'))};",
    f"window.PIVOT_WEEKS = {json.dumps(PIVOT_WEEKS)};",
    f"window.DQS_ROWS = {json.dumps(DQS_ROWS, separators=(',', ':'))};",
    "window.SENSOR_READINGS = {};",
]
OUT.write_text("\n".join(payload), encoding="utf-8")
print(f"data.js written - {OUT.stat().st_size / 1024:.0f} KB")

print("Writing per-sensor readings files...")
readings_dir = ROOT / "readings"
readings_dir.mkdir(exist_ok=True)
for row in DQS_ROWS:
    site_name = row["site_name"]
    site_id   = row["site_id"]
    points    = SENSOR_READINGS.get(site_name, [])
    content   = f'window.SENSOR_READINGS[{json.dumps(site_name)}]={json.dumps(points, separators=(",", ":"))};'
    (readings_dir / f"{site_id}.js").write_text(content, encoding="utf-8")
print(f"  {len(DQS_ROWS)} files written to readings/")
