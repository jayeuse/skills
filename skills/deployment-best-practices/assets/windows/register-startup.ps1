# Run once as Administrator, after the service account owns the imported distribution.
# Keep both scripts in a folder that only administrators can write to.
param(
    [Parameter(Mandatory = $true)][string]$Account,
    [string]$Distro = "app",
    [int[]]$Ports = @(80, 443),
    [switch]$ForwardPorts  # only without mirrored networking; the account must then be an administrator
)
$ErrorActionPreference = "Stop"

$script = Join-Path $PSScriptRoot "start-app.ps1"
$arguments = "-NoProfile -ExecutionPolicy Bypass -File `"$script`" -Distro $Distro"
if ($ForwardPorts) { $arguments += " -ForwardPorts $($Ports -join ',')" }
$runLevel = if ($ForwardPorts) { "Highest" } else { "Limited" }

$credential = Get-Credential -UserName "$env:COMPUTERNAME\$Account" -Message "Password of the account that owns WSL"

$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $arguments

# At startup, and again every minute in case it stopped.
$trigger = New-ScheduledTaskTrigger -AtStartup
$trigger.Repetition = (New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)).Repetition

# Without ExecutionTimeLimit zero, Task Scheduler stops the task after 72 hours.
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew `
    -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) -StartWhenAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -DontStopOnIdleEnd -Priority 4

# A stored password lets the task run when nobody is signed in.
Register-ScheduledTask -TaskName "app-wsl" -Action $action -Trigger $trigger -Settings $settings `
    -User $credential.UserName -Password $credential.GetNetworkCredential().Password `
    -RunLevel $runLevel -Force | Out-Null

foreach ($port in $Ports) {
    $name = "app-web-$port"
    if (-not (Get-NetFirewallRule -Name $name -ErrorAction SilentlyContinue)) {
        New-NetFirewallRule -Name $name -DisplayName "App web $port" -Direction Inbound -Protocol TCP `
            -LocalPort $port -Profile Private -RemoteAddress LocalSubnet -Action Allow | Out-Null
    }
    # Mirrored networking also needs a rule on the WSL virtual machine.
    if (-not $ForwardPorts -and -not (Get-NetFirewallHyperVRule -Name $name -ErrorAction SilentlyContinue)) {
        New-NetFirewallHyperVRule -Name $name -DisplayName "App web $port" -Direction Inbound `
            -VMCreatorId '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}' -Protocol TCP -LocalPorts $port `
            -Profiles Private -Action Allow | Out-Null
    }
}

Start-ScheduledTask -TaskName "app-wsl"
Write-Host "Registered. Restart the PC, do not sign in, and test from another device."
