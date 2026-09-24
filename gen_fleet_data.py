"""Generate fleet-data.js for the root Level Sensor Overview dashboard.

Reads:
  E:\\gold\\unified_levelmeter_qc_kpis\\mh_daily_kpis.csv   -- daily per-sensor coverage
  E:\\gold\\unified_levelmeter_qc_kpis\\mh_triggers.csv     -- event alerts

Run from the Smart Cover Sensor root folder:
    python gen_fleet_data.py

Outputs fleet-data.js with window.FLEET_DATA containing:
  trend_90d         -- avg uptime % per vendor per day over last 90 days
  trend_90d_by_area -- avg uptime % per vendor per day over last 90 days, split by service area
  sensor_uptime_90d -- per-sensor avg uptime % over last 90 days, keyed by vendor then site_name
  vendor_summary    -- per-vendor 30-day avg uptime, sensor count, below-95 count
  active_alerts     -- top-20 recent alerts sorted by severity then time
  action_count      -- count of ACTION-level alerts in last 30 days
  total_sensors     -- total sensors monitored
"""

import json, pathlib, re
import pandas as pd
from datetime import datetime, timedelta

ROOT      = pathlib.Path(__file__).parent
DASH      = ROOT / "dashboard"
OUT       = DASH / "fleet-data.js"

PATH_KPIS        = r"E:\gold\unified_levelmeter_qc_kpis\mh_daily_kpis.csv"
PATH_TRIGGERS    = r"E:\gold\unified_levelmeter_qc_kpis\mh_triggers.csv"
PATH_UC_MAINT    = r"E:\landing\uscubed\maintenance\new_maintenance.csv"

DATA_JS = {
    "ADS":        DASH / "ADS"        / "data.js",
    "SmartCover": DASH / "SmartCover" / "data.js",
    "USCubed":    DASH / "USCubed"    / "data-core.js",
}

def load_dqs_rows(js_path):
    text = js_path.read_text(encoding="utf-8")
    m = re.search(r"window\.DQS_ROWS\s*=\s*(\[.*?\]);", text, re.S)
    return json.loads(m.group(1)) if m else []

def count_dqs_rows(js_path):
    # Count site_name occurrences as a fast proxy for row count
    return len(re.findall(r'"site_name":', js_path.read_text(encoding="utf-8")))

VENDOR_MAP = {
    "ads":        "ADS",
    "smartcover": "SmartCover", "smart cover": "SmartCover",
    "uscubed":    "USCubed",    "us cubed":    "USCubed",    "u.s.cubed": "USCubed",
}

def norm_vendor(v):
    return VENDOR_MAP.get(str(v).strip().lower(), str(v))

# ── Load KPIs ──────────────────────────────────────────────────────────────
print("Reading mh_daily_kpis.csv...")
kpis = pd.read_csv(PATH_KPIS, dtype={"mh_id": str})
kpis = kpis[kpis["mh_id"].notna() & (kpis["mh_id"].str.strip() != "")]
kpis["vendor"] = kpis["vendor"].apply(norm_vendor)
kpis["date"]   = pd.to_datetime(kpis["date"], errors="coerce")
kpis = kpis.dropna(subset=["date"])

# completeness_frac matches Fleet Dashboard column preference; clip to 1 handles
# high-frequency sensors (ADS) that can exceed 1.0
up_col = next((c for c in ["completeness_frac", "coverage_frac"] if c in kpis.columns))
kpis["uptime_pct"] = pd.to_numeric(kpis[up_col], errors="coerce").clip(0, 1) * 100
kpis["uptime_pct"] = kpis["uptime_pct"].fillna(0)

anchor = kpis["date"].max()
cut90  = anchor - timedelta(days=89)
cut30  = anchor - timedelta(days=29)
k90    = kpis[kpis["date"] >= cut90].copy()
k30    = kpis[kpis["date"] >= cut30].copy()

# Sensor counts + site_name -> service_area lookup from each vendor's data.js
print("Reading sensor counts + service areas from data.js...")
DEPLOYED  = {}
SITE_AREA = {}  # vendor -> {site_name: service_area}
for vendor, js_path in DATA_JS.items():
    if not js_path.exists():
        print(f"  WARNING: {js_path} not found")
        DEPLOYED[vendor]  = 0
        SITE_AREA[vendor] = {}
        continue
    rows = load_dqs_rows(js_path)
    DEPLOYED[vendor]  = len(rows)
    SITE_AREA[vendor] = {r["site_name"]: (r.get("service_area") or "") for r in rows}
    print(f"  {vendor}: {DEPLOYED[vendor]} sensors")

# USCubed active sites: New Maintenance file, deviceID not null
print("Reading USCubed New Maintenance for active site list...")
uc_maint = pd.read_csv(PATH_UC_MAINT)
UC_ACTIVE_SITES = set(
    uc_maint.loc[uc_maint["deviceID"].notna(), "siteName"].dropna().str.strip().unique()
)
print(f"  USCubed active sites (deviceID not null): {len(UC_ACTIVE_SITES)}")

print(f"  Date range in KPIs: {kpis['date'].min().date()} to {anchor.date()}")
print(f"  Vendors found: {sorted(kpis['vendor'].unique())}")

# service_area per row, joined from each vendor's site_name -> service_area lookup
k90["service_area"] = ""
for vendor, lookup in SITE_AREA.items():
    mask = k90["vendor"] == vendor
    k90.loc[mask, "service_area"] = k90.loc[mask, "mh_id"].map(lookup).fillna("")

# count of deployed (USCubed: active) sensors per vendor+area, for area-trend averaging
AREA_TOTALS = {}
for vendor, lookup in SITE_AREA.items():
    sites = [s for s in lookup if vendor != "USCubed" or s in UC_ACTIVE_SITES]
    for s in sites:
        area = lookup.get(s) or ""
        if not area:
            continue
        AREA_TOTALS[(vendor, area)] = AREA_TOTALS.get((vendor, area), 0) + 1

# ── 90-day trend (fleet avg uptime per vendor per day) ────────────────────
print("Building 90-day trend...")
trend_90d = {}
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k90[k90["vendor"] == vendor]
    if vendor == "USCubed":
        vk = vk[vk["mh_id"].isin(UC_ACTIVE_SITES)]
    total = len(UC_ACTIVE_SITES) if vendor == "USCubed" else DEPLOYED.get(vendor, 0)
    if vk.empty or not total:
        trend_90d[vendor] = {"dates": [], "uptime": []}
        continue
    dg = vk.groupby("date")["uptime_pct"].sum().reset_index().sort_values("date")
    dg["uptime_pct"] = (dg["uptime_pct"] / total).round(1)
    trend_90d[vendor] = {
        "dates":  dg["date"].dt.strftime("%Y-%m-%d").tolist(),
        "uptime": [round(float(v), 1) for v in dg["uptime_pct"]],
    }

# ── 90-day trend, split by service area (for the Service Area filter) ─────
print("Building 90-day trend by service area...")
trend_90d_by_area = {}
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k90[(k90["vendor"] == vendor) & (k90["service_area"] != "")]
    if vendor == "USCubed":
        vk = vk[vk["mh_id"].isin(UC_ACTIVE_SITES)]
    for area, grp in vk.groupby("service_area"):
        total = AREA_TOTALS.get((vendor, area), 0)
        if grp.empty or not total:
            continue
        dg = grp.groupby("date")["uptime_pct"].sum().reset_index().sort_values("date")
        dg["uptime_pct"] = (dg["uptime_pct"] / total).round(1)
        trend_90d_by_area.setdefault(area, {})[vendor] = {
            "dates":  dg["date"].dt.strftime("%Y-%m-%d").tolist(),
            "uptime": [round(float(v), 1) for v in dg["uptime_pct"]],
        }

# ── Per-sensor 90-day avg uptime (drives the map's Uptime legend/buckets) ─
print("Building per-sensor 90-day uptime...")
sensor_uptime_90d = {}
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k90[k90["vendor"] == vendor]
    if vendor == "USCubed":
        vk = vk[vk["mh_id"].isin(UC_ACTIVE_SITES)]
    per_sensor = vk.groupby("mh_id")["uptime_pct"].mean()
    sensor_uptime_90d[vendor] = {mh_id: round(float(v), 1) for mh_id, v in per_sensor.items()}

# ── Vendor summary (90-day window) ────────────────────────────────────────
print("Building vendor summary...")
vendor_summary = []
for vendor in ["ADS", "SmartCover", "USCubed"]:
    vk = k90[k90["vendor"] == vendor]
    if vendor == "USCubed":
        vk = vk[vk["mh_id"].isin(UC_ACTIVE_SITES)]
    total = len(UC_ACTIVE_SITES) if vendor == "USCubed" else DEPLOYED.get(vendor, 0)
    if vk.empty or not total:
        continue
    per_sensor = vk.groupby("mh_id")["uptime_pct"].mean()
    missing    = max(0, total - len(per_sensor))
    vendor_summary.append({
        "vendor":         vendor,
        "total_deployed": total,
        "avg_uptime":     round(float(per_sensor.sum()) / total, 1),
        "below_95":       int((per_sensor < 95).sum()) + missing,
    })

# ── Recent alerts (last 30 days, ACTION/WATCH first) ─────────────────────
print("Reading mh_triggers.csv...")
trg = pd.read_csv(PATH_TRIGGERS, dtype={"mh_id": str})
trg = trg[trg["mh_id"].notna() & (trg["mh_id"].str.strip() != "")]
trg["vendor"]       = trg["vendor"].apply(norm_vendor)
trg["trigger_time"] = pd.to_datetime(trg["trigger_time"], errors="coerce")
trg = trg.dropna(subset=["trigger_time"])

sev_rank    = {"ACTION": 0, "WATCH": 1, "ADVISORY": 2}
trg_30      = trg[trg["trigger_time"] >= (anchor - timedelta(days=30))].copy()
trg_30["_rank"] = trg_30["severity"].map(sev_rank).fillna(3)
trg_30      = trg_30.sort_values(["_rank", "trigger_time"], ascending=[True, False])

active_alerts = [
    {
        "mh_id":        str(r["mh_id"]),
        "vendor":       str(r["vendor"]),
        "trigger_time": r["trigger_time"].strftime("%Y-%m-%d %H:%M"),
        "severity":     str(r["severity"]),
        "message":      str(r.get("message", "")),
    }
    for _, r in trg_30.head(20).iterrows()
]

action_count  = int(trg_30[trg_30["severity"] == "ACTION"].shape[0])
total_sensors = sum(v["total_deployed"] for v in vendor_summary)

# area_totals as {vendor: {area: count}} — lets the frontend weight-average
# multiple selected service areas together when combining trend_90d_by_area
area_totals = {}
for (vendor, area), count in AREA_TOTALS.items():
    area_totals.setdefault(vendor, {})[area] = count

# ── Write fleet-data.js ───────────────────────────────────────────────────
data = {
    "generated_at":       datetime.now().strftime("%Y-%m-%d %H:%M"),
    "anchor_date":        anchor.strftime("%Y-%m-%d"),
    "trend_90d":          trend_90d,
    "trend_90d_by_area":  trend_90d_by_area,
    "area_totals":        area_totals,
    "sensor_uptime_90d":  sensor_uptime_90d,
    "vendor_summary":     vendor_summary,
    "active_alerts":      active_alerts,
    "action_count":       action_count,
    "total_sensors":      total_sensors,
}

OUT.write_text(f"window.FLEET_DATA = {json.dumps(data, indent=2)};\n", encoding="utf-8")

print(f"\nWritten -> {OUT}")
print(f"  Trend data points : {sum(len(v['dates']) for v in trend_90d.values())}")
print(f"  Service areas     : {len(trend_90d_by_area)}")
print(f"  Alerts (30d)      : {len(active_alerts)}")
print(f"  Action alerts     : {action_count}")
for v in vendor_summary:
    print(f"  {v['vendor']:12s}  avg={v['avg_uptime']}%  n={v['total_deployed']}  below95={v['below_95']}")
