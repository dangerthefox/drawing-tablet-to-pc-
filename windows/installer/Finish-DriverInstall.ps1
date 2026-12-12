# Runs elevated at the next sign-in after the user opted into test-signing.
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$inf = Join-Path $root "driver\DrawingTabletDriver.inf"
$helper = Join-Path $root "DrawingTabletDevice.exe"

try {
    & pnputil.exe /add-driver $inf /install
    if ($LASTEXITCODE -ne 0) { throw "PnPUtil failed with exit code $LASTEXITCODE" }

    Start-Process -FilePath $helper -ArgumentList "--background" -WindowStyle Hidden
    Start-Sleep -Seconds 3

    Write-Host "Drawing Tablet virtual display driver is installed. Start the receiver from the Start Menu shortcut."
} catch {
    Add-Type -AssemblyName PresentationFramework
    [System.Windows.MessageBox]::Show($_.Exception.Message, "Drawing Tablet setup failed") | Out-Null
    throw
} finally {
    & schtasks.exe /Delete /TN "DrawingTabletFinishInstall" /F | Out-Null
}
