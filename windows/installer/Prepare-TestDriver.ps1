# Elevated setup helper. Test-signing is optional and intended only for development.
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$driver = Join-Path $root "driver"
$certificate = Join-Path $driver "DrawingTabletTest.cer"
$finish = Join-Path $root "Finish-DriverInstall.ps1"

foreach ($path in @($certificate, (Join-Path $driver "DrawingTabletDriver.inf"), $finish)) {
    if (-not (Test-Path $path)) { throw "Required test driver file is missing: $path" }
}

try {
    $secureBoot = Confirm-SecureBootUEFI -ErrorAction Stop
    if ($secureBoot) {
        throw "Secure Boot is enabled. Windows will not allow test-signing mode while Secure Boot is enabled. Do not disable it unless you understand the security trade-off. The app files are installed, but the virtual driver was not enabled."
    }
} catch {
    if ($_.Exception.Message -like "Secure Boot is enabled*") { throw }
    # Legacy BIOS systems do not expose Secure Boot; continue to bcdedit.
}

Import-Certificate -FilePath $certificate -CertStoreLocation Cert:\LocalMachine\Root | Out-Null
Import-Certificate -FilePath $certificate -CertStoreLocation Cert:\LocalMachine\TrustedPublisher | Out-Null

& bcdedit.exe /set testsigning on
if ($LASTEXITCODE -ne 0) {
    throw "Could not enable Windows test-signing mode. Check Secure Boot and run setup as Administrator."
}

$taskName = "DrawingTabletFinishInstall"
$command = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "' + $finish + '"'
& schtasks.exe /Create /TN $taskName /SC ONLOGON /TR $command /RL HIGHEST /F
if ($LASTEXITCODE -ne 0) {
    throw "Could not schedule the driver finish step. After reboot, run Finish-DriverInstall.ps1 as Administrator."
}

Write-Host "Test certificate trusted. Windows test-signing mode enabled."
Write-Host "Restart Windows. The driver install will finish automatically at next sign-in."
