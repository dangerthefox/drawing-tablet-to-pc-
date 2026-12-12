# Run from an elevated PowerShell in the extracted driver package directory.
$ErrorActionPreference = "Stop"
$inf = Join-Path $PSScriptRoot "DrawingTabletDriver.inf"
$helper = Join-Path $PSScriptRoot "DrawingTabletDevice.exe"
$receiver = Join-Path $PSScriptRoot "DrawingTabletReceiver.exe"

if (-not ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw "Open PowerShell as Administrator and run this script again."
}
foreach ($required in @($inf, $helper)) {
    if (-not (Test-Path $required)) { throw "Required file not found: $required" }
}

Write-Host "Staging the signed Drawing Tablet driver package..."
pnputil.exe /add-driver $inf /install
if ($LASTEXITCODE -ne 0) { throw "pnputil failed with exit code $LASTEXITCODE" }

Write-Host "Creating the virtual display device..."
$deviceProcess = Start-Process -FilePath $helper -PassThru
try {
    Start-Sleep -Seconds 3
    if ($deviceProcess.HasExited) {
        throw "The device helper exited early. Check its console output for the error."
    }

    if (Test-Path $receiver) {
        Write-Host "Starting screen streaming from monitor 2 (the virtual display)."
        & $receiver --monitor 2
        if ($LASTEXITCODE -ne 0) { throw "Receiver exited with code $LASTEXITCODE" }
    }
    else {
        Write-Warning "DrawingTabletReceiver.exe is not in this folder. The virtual display is created, but screen streaming is not started."
        Write-Host "Keep the DrawingTabletDevice window open. Press Ctrl+C to stop this script."
        while (-not $deviceProcess.HasExited) { Start-Sleep -Seconds 2 }
    }
}
finally {
    if (-not $deviceProcess.HasExited) { Stop-Process -Id $deviceProcess.Id -Force }
}
