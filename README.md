# Windows Handoff Package

This folder contains the support files needed alongside the copied Power BI project workspace on the Windows machine.

## Put These Files Next To

Place these files in the root of:

`E:\workspace_cohww\workspace_cohww_wwip\wwip_team_projects\Parth\Smart Cover Sensor`

That folder should already contain:

- `ADS\`
- `SmartCover\`
- `USCubed\`
- `References\`

## Files Included

- `SKILL.md`
  - Rewritten project skill for the multi-vendor Power BI to HTML dashboard workflow
- `level-sensor-dashboard-project-brief.md`
  - Cleaned and structured scope / requirements brief from the transcript
- `inspection-summary.md`
  - Summary of the vendor Power BI inputs already inspected

## Recommended Windows Setup

- Keep the full `.pbip`, `.Report`, and `.SemanticModel` contents for all three vendors
- Have Power BI Desktop installed if you want Claude Code to inspect report behavior visually
- Have AWS CLI configured if any source-path validation against S3 is needed

## Recommended Starting Point

On the Windows machine, start by reading:

1. `level-sensor-dashboard-project-brief.md`
2. `inspection-summary.md`
3. `SKILL.md`

Then use the vendor folders as the primary reference inputs.
