# Runs elevated at the next sign-in after the user opted into test-signing.
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$inf = Join-Path $root "driver\DrawingTabletDriver.inf"
$helper = Join-Path $root "DrawingTabletDevice.exe"
$receiver = Join-Path $root "DrawingTabletReceiver.exe"

try {
    & pnputil.exe /add-driver $inf /install
    if ($LASTEXITCODE -ne 0) { throw "PnPUtil failed with exit code $LASTEXITCODE" }

    Start-Process -FilePath $helper -ArgumentList "--background" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    Start-Process -FilePath $receiver -ArgumentList "--monitor 2 --input-monitor 2 --fps 30 --quality 70" -WindowStyle Hidden

    Write-Host "Drawing Tablet virtual display is installed and running."
} catch {
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show($_.Exception.Message, "Drawing Tablet setup failed") | Out-Null
    throw
} finally {
    & schtasks.exe /Delete /TN "DrawingTabletFinishInstall" /F | Out-Null
}
