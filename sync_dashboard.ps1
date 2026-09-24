# sync_dashboard.ps1
# Populates .\dashboard\ with deployable web files only (no Python scripts, PBI files, docs, etc.).
# Run from the Smart Cover Sensor project root after regenerating any data files.
#
#   powershell -ExecutionPolicy Bypass -File sync_dashboard.ps1
#
# Future: to push to E: drive, append:
#   robocopy ".\dashboard" "E:\workspace_cohww\workspace_cohww_wwip\wwip_team_projects\Parth\Smart Cover Sensor\html" /MIR /R:2 /W:5

$root      = $PSScriptRoot
$dashboard = Join-Path $root "dashboard"

function Copy-WebFile($rel) {
    $src = Join-Path $root $rel
    if (-not (Test-Path $src)) { return }
    $dst = Join-Path $dashboard $rel
    $dir = Split-Path $dst -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
    Copy-Item -Force $src $dst
    Write-Host "  copied  $rel"
}

function Copy-WebDir($rel) {
    $src = Join-Path $root $rel
    if (-not (Test-Path $src)) { return }
    $dst = Join-Path $dashboard $rel
    robocopy $src $dst /MIR /R:1 /W:1 | Out-Null
    Write-Host "  synced  $rel\"
}

Write-Host ""
Write-Host "Building dashboard/ staging folder..." -ForegroundColor Cyan
Write-Host ""

# ── Root files ──────────────────────────────────────────────────────────────
foreach ($f in @("index.html", "styles.css", "logo.png", "fleet-data.js")) {
    Copy-WebFile $f
}

# ── ADS ─────────────────────────────────────────────────────────────────────
foreach ($f in @("ADS\index.html", "ADS\styles.css", "ADS\data.js")) {
    Copy-WebFile $f
}
Copy-WebDir "ADS\assets"
Copy-WebDir "ADS\readings"

# ── SmartCover ───────────────────────────────────────────────────────────────
foreach ($f in @("SmartCover\index.html", "SmartCover\styles.css", "SmartCover\data.js")) {
    Copy-WebFile $f
}
Copy-WebDir "SmartCover\assets"
Copy-WebDir "SmartCover\readings"

# ── USCubed ──────────────────────────────────────────────────────────────────
$us3Files = @("USCubed\index.html", "USCubed\styles.css", "USCubed\data-core.js",
              "USCubed\data-YR21.js", "USCubed\data-YR22.js", "USCubed\data-YR23.js",
              "USCubed\data-YR24.js", "USCubed\data-YR25.js")
foreach ($f in $us3Files) { Copy-WebFile $f }
Copy-WebDir "USCubed\assets"
Copy-WebDir "USCubed\readings"

Write-Host ""
Write-Host "Done. dashboard/ is ready." -ForegroundColor Green
Write-Host "  To push to E: drive, run:"
Write-Host '  robocopy ".\dashboard" "E:\workspace_cohww\workspace_cohww_wwip\wwip_team_projects\Parth\Smart Cover Sensor\html" /MIR /R:2 /W:5' -ForegroundColor DarkGray
Write-Host ""
