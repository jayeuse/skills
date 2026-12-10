# Action of the boot task (see register-startup.ps1). Runs as the account that owns the distribution.
# Stays attached, because WSL stops a distribution that nothing in Windows holds open.
param(
    [string]$Distro = "app",
    [string]$ForwardPorts = ""  # "80,443" only without mirrored networking; needs administrator rights
)
$ErrorActionPreference = "Stop"

while ($true) {
    if ($ForwardPorts) {
        # With NAT networking the address can change at every start.
        $line = wsl.exe -d $Distro -- ip -4 -o addr show eth0
        if ("$line" -match 'inet (\d+\.\d+\.\d+\.\d+)') {
            $address = $Matches[1]
            foreach ($port in $ForwardPorts.Split(",")) {
                netsh interface portproxy delete v4tov4 listenport=$port listenaddress=0.0.0.0 | Out-Null
                netsh interface portproxy add v4tov4 listenport=$port listenaddress=0.0.0.0 connectport=$port connectaddress=$address | Out-Null
            }
        }
    }

    wsl.exe -d $Distro --exec sleep infinity

    # Reached only when WSL ended, for example after "wsl --update". Attach again.
    Start-Sleep -Seconds 30
}
