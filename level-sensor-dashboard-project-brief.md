# Level Sensor Analytics Dashboard Project Brief

## Overview

The goal of this project is to migrate the existing level sensor analytics currently spread across Power BI and vendor tools into a new HTML-based dashboard platform.

This dashboard should support:

1. Monitoring level sensor data across vendors
2. Tracking sensor behavior and trends over time
3. Allowing users to easily extract level sensor datasets for a selected site, basin, or sensor

## Objective

Build a new HTML dashboard for level sensor analytics that provides both:

- A real-time view covering the current date through the last 90 days
- A historical view covering the full available data period

The dashboard should help users:

- Understand sensor uptime and performance trends
- See how sensors are behaving within each basin or site
- Drill into detailed sensor readings
- Export data for analytics and reporting

## Data Sources

The system receives level sensor datasets from three vendors:

- `USCube`
- `ADS`
- `SmartCover`

The schema is described as consistent across all three vendor datasets.

## Sensor Counts

Current approximate sensor counts by vendor:

- `ADS`: 160 sensors
- `SmartCover`: 127 sensors
- `USCube`: approximately 2,752 to 2,755 sensors

## Current State

There is already an existing dashboard, but it is limited in scope:

- It only supports 90-day trends
- It does not provide the full historical period
- It does not fully support the desired analytics and export workflow across all sensor datasets

There are also vendor-specific tools or dashboards in use today, including SmartCover, but not all of them may be directly accessible.

## Required Platform Capabilities

The new platform should provide three core functions:

1. Monitor the level sensor datasets
2. Track sensor behavior and trends over time
3. Allow easy extraction/export of level sensor data for a given site, basin, or sensor

## Top-Level Dashboard Requirements

The top-level dashboard should include:

- A central map
- An overview of level sensors across all vendors
- Distinct colors for different vendors
- A summary tab or section showing the distribution and count of sensors by vendor
- Search functionality for sensors and sites
- Click-through navigation from a sensor or site into a detail page

The dashboard should resemble the structure of the existing reference dashboards where useful, but this will be a newly built HTML dashboard rather than a direct copy.

## Detail Page Requirements

When a user clicks into a site or basin, the detail view should show:

- All associated sensor information for that site or basin
- Relevant callout numbers / summary metrics
- Sensor readings and trends
- Visual indicators showing whether sensors are behaving normally or abnormally

The dashboard is intended to help users identify patterns such as:

- Sensors trending down, then up, then flat
- Sensors showing breakage or irregular behavior
- Sensors performing well versus poorly
- Basins with high numbers of problematic sensors

## Trend and Analytics Expectations

The main purpose of the dashboard is not just uptime reporting. It should help users understand:

- How many sensors exist within a basin
- How those sensors are behaving over time
- Whether the sensor patterns suggest normal operation, shallow/deep/moderate level behavior, or potential issues
- Which sensors are considered "bad" or unreliable

The existing trend views are useful, but the new dashboard should extend those insights beyond the current 90-day limitation and support the full historical record.

## Export Requirements

Users should be able to export CSV data for a selected:

- Basin
- Site
- Sensor set
- Time period

The export should include fields such as:

- Site name
- Date/time
- Level readings

If available, the export should preserve the relevant sensor identifiers as well.

## UX / Interaction Notes

Desired interaction patterns include:

- Clicking a site or sensor from the dashboard to open a detailed view
- Zooming into map selections
- Using search to quickly find a site or sensor ID
- Viewing charts and summary information in a clean, structured layout

The SmartCover vendor interface was mentioned as a useful visual reference, even if direct access is limited.

## Priority

This project was described as a priority item.

## Inputs Still Needed

The following items were mentioned as follow-up inputs for this work:

- Locations or links to the existing Power BI dashboards for reference
- Any screenshots or examples from vendor tools, especially SmartCover
- Clarification on the exact definitions for some current trend graphs and metrics
- Confirmation of the final historical data range available for each vendor
- Clarification of the exact export columns and filters required

## Open Questions

Some points in the transcript were unclear and should be confirmed before implementation:

- Should the new HTML dashboard replace all current Power BI usage or run alongside it?
- What are the exact definitions of the current status categories and trend colors?
- What does "good" versus "bad" sensor behavior mean in measurable terms?
- Are all three vendor datasets already available in one consolidated source, or do they need to be merged?
- What user roles or permissions are needed for exports and vendor-specific views?
- Is the main drill-down level the site, basin, sensor, or all three?

## Suggested Working Summary

Build a new HTML-based level sensor analytics dashboard that consolidates data from `USCube`, `ADS`, and `SmartCover`, supports a top-level map and vendor overview, allows users to search and drill into site/basin/sensor detail pages, shows both recent and full historical trends, and enables CSV export of sensor readings for analysis.
