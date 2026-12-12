$ErrorActionPreference = "Stop"
$rules = @(
  @{ Name = "DrawingTablet-Touch"; Port = 8765; Display = "Drawing Tablet touch input" },
  @{ Name = "DrawingTablet-Display"; Port = 8766; Display = "Drawing Tablet screen stream" }
)
foreach ($rule in $rules) {
  Get-NetFirewallRule -Name $rule.Name -ErrorAction SilentlyContinue | Remove-NetFirewallRule
  New-NetFirewallRule -Name $rule.Name -DisplayName $rule.Display -Direction Inbound -Action Allow -Protocol TCP -LocalPort $rule.Port -Profile Private | Out-Null
}
Write-Host "Firewall rules created for private networks (TCP 8765 and 8766)."
