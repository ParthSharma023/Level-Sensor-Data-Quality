# Data Quality Tracker- US3 — Source Paths

| Table | E: Drive Path | Type |
|---|---|---|
| dqr_us_cubed_detailed_diagnostics | `E:\processed\data_quaility_checker\dqr_us_cubed_detailed_diagnostics` | Parquet folder |
| dqr_us_cubed_weekly_quality | `E:\processed\data_quaility_checker\dqr_us_cubed_weekly_quality` | Parquet folder |
| dqr_us_cubed_maintenance_schedule | `E:\processed\data_quaility_checker\dqr_us_cubed_maintenance_schedule` | Parquet folder |
| wwip_api_uscubed_site_metadata | `E:\processed\api_vendors\uscubed\wwip_api_uscubed_site_metadata` | Parquet folder — ⚠️ DO NOT use for device ID mapping |
| wwip_uscubed_api_and_historical | `E:\processed\api_vendors\uscubed\wwip_uscubed_api_and_historical` | Parquet folder — raw sensor readings (API + historical combined) |
| Manholes | `E:\landing\GIS Database\01_Infrastructure\Sewer_Network\Manholes.csv` | CSV — GIS coordinates, SERVICE_AR, METERBASIN |
| Last Refresh Date/TIme | Dynamic — `DateTime.LocalNow()` (no external file) | Dynamic |

## Maintenance Files (E:\landing\uscubed\maintenance\)

| File | Path | Key Columns | Use |
|---|---|---|---|
| new_maintenance.csv | `E:\landing\uscubed\maintenance\new_maintenance.csv` | siteID, siteName, deviceID, longitude, latitude, manholeDepth, meterID | **Authoritative device ID mapping** — use instead of wwip_api_uscubed_site_metadata |
| maitenance.csv | `E:\landing\uscubed\maintenance\maitenance.csv` | siteid, sitename, deviceid, issuetype, status, createddate | Historical maintenance visits |
| device_replacements.csv | `E:\landing\uscubed\maintenance\device_replacements.csv` | siteID, siteName, deviceID, replacementDate | Device replacement history |

## All paths verified on E: drive as of 2026-06-16
