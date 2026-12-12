$ErrorActionPreference = "SilentlyContinue"
"DrawingTablet-Touch","DrawingTablet-Display" | ForEach-Object {
  Get-NetFirewallRule -Name $_ | Remove-NetFirewallRule
}
