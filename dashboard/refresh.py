"""Refresh the fleet overview dashboard (fleet-data.js).

Reads gold-layer KPI CSVs and each vendor's data.js for sensor counts,
then writes fleet-data.js into this directory.

Run hourly alongside the per-vendor refresh scripts.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "scripts"))

from common import acquire_lock, log, release_lock

# ── Source paths ───────────────────────────────────────────────────────────────
PATH_KPIS     = Path(r"E:\gold\unified_levelmeter_qc_kpis\mh_daily_kpis.csv")
PATH_TRIGGERS = Path(r"E:\gold\unified_levelmeter_qc_kpis\mh_triggers.csv")
PATH_UC_MAINT = Path(r"E:\landing\uscubed\maintenance\new_maintenance.csv")

DATA_JS = {
    "ADS":        HERE / "ADS"        / "data.js",
    "SmartCover": HERE / "SmartCover" / "data.js",
    "USCubed":    HERE / "USCubed"    / "data-core.js",
}

VENDOR_MAP = {
    "ads":        "ADS",
    "smartcover": "SmartCover", "smart cover": "SmartCover",
    "uscubed":    "USCubed",    "us cubed":    "USCubed",    "u.s.cubed": "USCubed",
}

WINDOWS = {
    "90d": 90,
    "30d": 30,
    "14d": 14,
}


def norm_vendor(v: object) -> str:
    return VENDOR_MAP.get(str(v).strip().lower(), str(v))


def count_dqs_rows(js_path: Path) -> int:
    return len(re.findall(r'"site_name":', js_path.read_text(encoding="utf-8")))


def read_dqs_rows(js_path: Path) -> list[dict]:
    text = js_path.read_text(encoding="utf-8")
    match = re.search(r"window\.DQS_ROWS\s*=\s*(\[.*?\]);", text, re.S)
    if not match:
        return []
    return json.loads(match.group(1))


def read_service_areas(js_path: Path) -> dict[str, str]:
    areas: dict[str, str] = {}
    for row in read_dqs_rows(js_path):
        area = str(row.get("service_area") or "").strip()
        if not area:
            continue
        for key in ("site_name", "site_id", "mh_number"):
            value = row.get(key)
            if value not in (None, ""):
                areas[str(value).strip()] = area
    return areas


def main() -> int:
    acquire_lock("fleet")
    try:
        log("Fleet refresh started")

        log("Reading mh_daily_kpis.csv...")
        kpis = pd.read_csv(PATH_KPIS, dtype={"mh_id": str})
        kpis = kpis[kpis["mh_id"].notna() & (kpis["mh_id"].str.strip() != "")]
        kpis["vendor"] = kpis["vendor"].apply(norm_vendor)
        kpis["date"]   = pd.to_datetime(kpis["date"], errors="coerce")
        kpis = kpis.dropna(subset=["date"])

        up_col = next(c for c in ["completeness_frac", "coverage_frac"] if c in kpis.columns)
        kpis["uptime_pct"] = pd.to_numeric(kpis[up_col], errors="coerce").clip(0, 1) * 100
        kpis["uptime_pct"] = kpis["uptime_pct"].fillna(0)

        today = pd.Timestamp(datetime.now().date())
        kpis["date_day"] = kpis["date"].dt.normalize()
        complete_kpis = kpis[kpis["date_day"] < today].copy()
        if complete_kpis.empty:
            complete_kpis = kpis.copy()
        anchor = complete_kpis["date_day"].max()
        k90 = complete_kpis[complete_kpis["date_day"] >= anchor - timedelta(days=89)].copy()

        log("Reading sensor counts from data.js files...")
        DEPLOYED: dict[str, int] = {}
        for vendor, js_path in DATA_JS.items():
            if not js_path.exists():
                log(f"  WARNING: {js_path} not found")
                DEPLOYED[vendor] = 0
            else:
                DEPLOYED[vendor] = count_dqs_rows(js_path)
                log(f"  {vendor}: {DEPLOYED[vendor]} sensors")

        service_area_maps = {
            vendor: read_service_areas(js_path) if js_path.exists() else {}
            for vendor, js_path in DATA_JS.items()
        }
        kpis["service_area"] = kpis.apply(
            lambda r: service_area_maps.get(r["vendor"], {}).get(str(r["mh_id"]).strip(), ""),
            axis=1,
        )
        complete_kpis["service_area"] = kpis.loc[complete_kpis.index, "service_area"]

        log("Reading USCubed New Maintenance for active site list...")
        uc_maint = pd.read_csv(PATH_UC_MAINT)
        # activityStatus is authoritative: a removed site can still carry a deviceID
        # (e.g. IBU01038), so deviceID-not-null lets pulled sensors back into the fleet.
        uc_present = uc_maint["activityStatus"].astype(str).str.strip().str.lower() == "present"
        UC_ACTIVE = set(
            uc_maint.loc[uc_present, "siteName"]
            .dropna().astype(str).str.strip().unique()
        )
        log(f"  USCubed active sites (activityStatus = present): {len(UC_ACTIVE)}")
        latest_source_date = kpis["date_day"].max()
        if latest_source_date > anchor:
            log(f"  Latest source date {latest_source_date.date()} excluded from fleet trend as incomplete")
        log(f"  KPI date range: {kpis['date'].min().date()} to {anchor.date()} complete anchor")

        # 90-day trend (avg uptime per vendor per day)
        trend_90d: dict = {}
        for vendor in ["ADS", "SmartCover", "USCubed"]:
            vk = k90[k90["vendor"] == vendor]
            if vendor == "USCubed":
                vk = vk[vk["mh_id"].isin(UC_ACTIVE)]
            total = len(UC_ACTIVE) if vendor == "USCubed" else DEPLOYED.get(vendor, 0)
            if vk.empty or not total:
                trend_90d[vendor] = {"dates": [], "uptime": []}
                continue
            dg = vk.groupby("date_day")["uptime_pct"].sum().reset_index().sort_values("date_day")
            dg["uptime_pct"] = (dg["uptime_pct"] / total).round(1)
            trend_90d[vendor] = {
                "dates":  dg["date_day"].dt.strftime("%Y-%m-%d").tolist(),
                "uptime": [round(float(v), 1) for v in dg["uptime_pct"]],
            }

        # Vendor summary
        vendor_summary = []
        for vendor in ["ADS", "SmartCover", "USCubed"]:
            vk = k90[k90["vendor"] == vendor]
            if vendor == "USCubed":
                vk = vk[vk["mh_id"].isin(UC_ACTIVE)]
            total = len(UC_ACTIVE) if vendor == "USCubed" else DEPLOYED.get(vendor, 0)
            if vk.empty or not total:
                continue
            per_sensor = vk.groupby("mh_id")["uptime_pct"].mean()
            missing    = max(0, total - len(per_sensor))
            vendor_summary.append({
                "vendor":         vendor,
                "total_deployed": total,
                "avg_uptime":     round(float(per_sensor.sum()) / total, 1),
                "below_95":       int((per_sensor < 95).sum()) + missing,
                "uptime_range":   f"{per_sensor.min():.1f}% – {per_sensor.max():.1f}%" if len(per_sensor) else "--",
            })

        def window_frame(days: int) -> pd.DataFrame:
            return complete_kpis[complete_kpis["date_day"] >= anchor - timedelta(days=days - 1)].copy()

        def vendor_total(vendor: str) -> int:
            return len(UC_ACTIVE) if vendor == "USCubed" else DEPLOYED.get(vendor, 0)

        def scoped_vendor_frame(frame: pd.DataFrame, vendor: str) -> pd.DataFrame:
            vk = frame[frame["vendor"] == vendor]
            if vendor == "USCubed":
                vk = vk[vk["mh_id"].isin(UC_ACTIVE)]
            return vk

        def build_trend(frame: pd.DataFrame) -> dict:
            trend: dict = {}
            for vendor in ["ADS", "SmartCover", "USCubed"]:
                vk = scoped_vendor_frame(frame, vendor)
                total = vendor_total(vendor)
                if vk.empty or not total:
                    trend[vendor] = {"dates": [], "uptime": []}
                    continue
                dg = vk.groupby("date_day")["uptime_pct"].sum().reset_index().sort_values("date_day")
                dg["uptime_pct"] = (dg["uptime_pct"] / total).round(1)
                trend[vendor] = {
                    "dates": dg["date_day"].dt.strftime("%Y-%m-%d").tolist(),
                    "uptime": [round(float(v), 1) for v in dg["uptime_pct"]],
                }
            return trend

        def build_vendor_summary(frame: pd.DataFrame) -> list[dict]:
            summary = []
            for vendor in ["ADS", "SmartCover", "USCubed"]:
                vk = scoped_vendor_frame(frame, vendor)
                total = vendor_total(vendor)
                if vk.empty or not total:
                    continue
                per_sensor = vk.groupby("mh_id")["uptime_pct"].mean()
                missing = max(0, total - len(per_sensor))
                summary.append({
                    "vendor": vendor,
                    "total_deployed": total,
                    "avg_uptime": round(float(per_sensor.sum()) / total, 1),
                    "below_95": int((per_sensor < 95).sum()) + missing,
                    "uptime_range": f"{per_sensor.min():.1f}% - {per_sensor.max():.1f}%" if len(per_sensor) else "--",
                })
            return summary

        def build_sensor_uptime(frame: pd.DataFrame) -> dict:
            uptime: dict = {}
            for vendor in ["ADS", "SmartCover", "USCubed"]:
                vk = scoped_vendor_frame(frame, vendor)
                per_sensor = vk.groupby("mh_id")["uptime_pct"].mean().round(1)
                uptime[vendor] = {str(k): float(v) for k, v in per_sensor.items()}
            return uptime

        def build_area_totals(frame: pd.DataFrame) -> dict:
            totals: dict = {}
            for vendor in ["ADS", "SmartCover", "USCubed"]:
                vk = scoped_vendor_frame(frame, vendor)
                if "service_area" not in vk.columns:
                    totals[vendor] = {}
                    continue
                totals[vendor] = (
                    vk.dropna(subset=["service_area"])
                    .groupby("service_area")["mh_id"]
                    .nunique()
                    .astype(int)
                    .to_dict()
                )
            return totals

        def build_area_trend(frame: pd.DataFrame, totals: dict) -> dict:
            area_trend: dict = {}
            if "service_area" not in frame.columns:
                return area_trend
            for area, ak in frame[frame["service_area"].notna()].groupby("service_area"):
                area = str(area)
                area_trend[area] = {}
                for vendor in ["ADS", "SmartCover", "USCubed"]:
                    vk = scoped_vendor_frame(ak, vendor)
                    total = totals.get(vendor, {}).get(area, 0)
                    if vk.empty or not total:
                        area_trend[area][vendor] = {"dates": [], "uptime": []}
                        continue
                    dg = vk.groupby("date_day")["uptime_pct"].sum().reset_index().sort_values("date_day")
                    dg["uptime_pct"] = (dg["uptime_pct"] / total).round(1)
                    area_trend[area][vendor] = {
                        "dates": dg["date_day"].dt.strftime("%Y-%m-%d").tolist(),
                        "uptime": [round(float(v), 1) for v in dg["uptime_pct"]],
                    }
            return area_trend

        frames = {key: window_frame(days) for key, days in WINDOWS.items()}
        trend_by_window = {key: build_trend(frame) for key, frame in frames.items()}
        vendor_summary_by_window = {key: build_vendor_summary(frame) for key, frame in frames.items()}
        sensor_uptime_by_window = {key: build_sensor_uptime(frame) for key, frame in frames.items()}
        area_totals_by_window = {key: build_area_totals(frame) for key, frame in frames.items()}
        area_trend_by_window = {
            key: build_area_trend(frame, area_totals_by_window[key])
            for key, frame in frames.items()
        }

        trend_90d = trend_by_window["90d"]
        vendor_summary = vendor_summary_by_window["90d"]

        # Recent alerts (last 30 days)
        log("Reading mh_triggers.csv...")
        trg = pd.read_csv(PATH_TRIGGERS, dtype={"mh_id": str})
        trg = trg[trg["mh_id"].notna() & (trg["mh_id"].str.strip() != "")]
        trg["vendor"]       = trg["vendor"].apply(norm_vendor)
        trg["trigger_time"] = pd.to_datetime(trg["trigger_time"], errors="coerce")
        trg = trg.dropna(subset=["trigger_time"])

        sev_rank = {"ACTION": 0, "WATCH": 1, "ADVISORY": 2}
        trg_30   = trg[trg["trigger_time"] >= anchor - timedelta(days=30)].copy()
        trg_30["_rank"] = trg_30["severity"].map(sev_rank).fillna(3)
        trg_30   = trg_30.sort_values(["_rank", "trigger_time"], ascending=[True, False])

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

        # Write fleet-data.js
        data = {
            "generated_at":   datetime.now().strftime("%Y-%m-%d %H:%M"),
            "anchor_date":    anchor.strftime("%Y-%m-%d"),
            "trend_90d":      trend_90d,
            "trend_90d_by_window": trend_by_window,
            "trend_90d_by_area": area_trend_by_window["90d"],
            "trend_90d_by_area_by_window": area_trend_by_window,
            "area_totals": area_totals_by_window["90d"],
            "area_totals_by_window": area_totals_by_window,
            "vendor_summary": vendor_summary,
            "vendor_summary_by_window": vendor_summary_by_window,
            "sensor_uptime_90d": sensor_uptime_by_window["90d"],
            "sensor_uptime_90d_by_window": sensor_uptime_by_window,
            "active_alerts":  active_alerts,
            "action_count":   action_count,
            "total_sensors":  total_sensors,
        }
        out = HERE / "fleet-data.js"
        out.write_text(f"window.FLEET_DATA = {json.dumps(data, indent=2)};\n", encoding="utf-8")

        log(f"Fleet refresh complete — {total_sensors} sensors, {len(active_alerts)} alerts")
        for v in vendor_summary:
            log(f"  {v['vendor']:12s}  avg={v['avg_uptime']}%  n={v['total_deployed']}  below95={v['below_95']}")

        return 0
    except Exception as exc:
        log(f"Fleet refresh failed: {exc}")
        return 1
    finally:
        release_lock("fleet")


if __name__ == "__main__":
    raise SystemExit(main())
