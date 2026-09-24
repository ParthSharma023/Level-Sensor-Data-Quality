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
