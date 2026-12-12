# Run from an elevated PowerShell in the extracted driver package directory.
$ErrorActionPreference = "Stop"
$inf = Join-Path $PSScriptRoot "DrawingTabletDriver.inf"
$helper = Join-Path $PSScriptRoot "DrawingTabletDevice.exe"

if (-not ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Open PowerShell as Administrator and run this script again."
}
if (-not (Test-Path $inf)) { throw "Driver INF not found: $inf" }
if (-not (Test-Path $helper)) { throw "Device helper not found: $helper" }

Write-Host "Staging the signed Drawing Tablet driver package..."
pnputil.exe /add-driver $inf /install
if ($LASTEXITCODE -ne 0) { throw "pnputil failed with exit code $LASTEXITCODE" }

Write-Host "Creating the virtual display device. Keep the helper window open while using the tablet."
& $helper
if ($LASTEXITCODE -ne 0) { throw "Device creation failed with exit code $LASTEXITCODE" }
