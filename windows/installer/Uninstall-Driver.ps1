$ErrorActionPreference = "Continue"

$packages = Get-WindowsDriver -Online -All | Where-Object {
    $_.OriginalFileName -like "*DrawingTabletDriver.inf*" -or $_.ProviderName -eq "Drawing Tablet Project"
}
foreach ($package in $packages) {
    if ($package.Driver -match "^oem\d+\.inf$") {
        & pnputil.exe /delete-driver $package.Driver /uninstall /force
    }
}

foreach ($store in @("Cert:\LocalMachine\Root", "Cert:\LocalMachine\TrustedPublisher")) {
    Get-ChildItem $store | Where-Object {
        $_.Subject -eq "CN=Drawing Tablet Development Test"
    } | Remove-Item -Force
}

Write-Host "Drawing Tablet driver package and development certificate cleanup completed."
Write-Host "Windows test-signing mode was left unchanged so other development drivers are not affected."
