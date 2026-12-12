# Manual driver package staging helper.
# Run elevated after installing the development certificate and enabling Windows test-signing.
$ErrorActionPreference = "Stop"
$inf = Join-Path $PSScriptRoot "DrawingTabletDriver.inf"
if (-not (Test-Path $inf)) { throw "Driver INF not found: $inf" }

if (-not ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Open PowerShell as Administrator and run this script again."
}

& pnputil.exe /add-driver $inf /install
if ($LASTEXITCODE -ne 0) {
    throw "PnPUtil failed with exit code $LASTEXITCODE. Confirm the catalog is signed and Windows test-signing is enabled."
}
Write-Host "Drawing Tablet driver package staged successfully."
