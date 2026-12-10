# Windows: WSL 2 and Docker Engine

WSL stops a distribution that nothing in Windows holds open, and systemd services do not keep it alive. The setup below holds it open. Follow all of it; each part closes a specific failure.

## What is proven

| Target | Status |
|---|---|
| Windows 11 Pro, Enterprise, Education, build 22621+, not domain-joined, network "Private" | Proven: serves the office network after a restart with nobody signed in |
| Windows Server | **Not proven.** Mirrored networking is reported unavailable, so use port forwarding. Run the whole acceptance test before you promise anything. A Linux VM (Hyper-V) avoids all of this |
| Domain-joined, Windows 11 Home, Windows 10 | Not tested. Say so, and test first |

   Wrong: Docker Desktop, started from your own sign-in
   Correct: Docker Engine in an imported distribution, owned by a service account, started by a boot task

## Parts

| Part | Setting | Why |
|---|---|---|
| Service account | A dedicated **standard** local user. "Log on as a batch job". Deny local, Remote Desktop, and network sign-in. Hidden from the sign-in screen | A WSL distribution belongs to one Windows user. Nobody signs in as this one |
| Distribution | Your own: a pinned Linux image, checksum verified, added with `wsl --import`. Docker Engine inside | Same system at every site |
| `/etc/wsl.conf` | `[boot] systemd=true`, `[interop] enabled=false`, `[automount] enabled=false` (mount only the backup drive) | Linux cannot start Windows programs or read Windows drives |
| `.wslconfig` | In the **service account's** profile, below | Settings are per user |
| Boot task | Registered by `register-startup.ps1` | Starts with nobody signed in |
| Power | Sleep and hibernate on mains power: Never | A sleeping PC serves nobody |

```ini
[general]
instanceIdleTimeout=-1   ; WSL 2.5.4 or later

[wsl2]
vmIdleTimeout=-1         ; both timeouts are needed
networkingMode=mirrored  ; Windows 11 22H2+
memory=6GB               ; set for this PC
```

The boot task needs all of these: trigger at startup, repeated every minute with "do not start a new instance"; run whether or not a user is signed in; **no time limit** (the default stops a task after 72 hours); restart on failure; battery restrictions off. Its action stays attached to the distribution and attaches again if `wsl.exe` ends, for example after a WSL update.

## Network (mirrored)

1. Open each product port twice: a Windows Firewall rule and a Hyper-V firewall rule for the WSL VM (`-VMCreatorId '{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}'`), both limited to the Private profile and the local network. `register-startup.ps1` does this.
2. Give the PC a fixed address (a DHCP reservation). `.local` names do not resolve across subnets.
3. The server PC cannot open its own LAN address in this mode. Test from **another device**; for use on the server itself, add a hosts entry for the app's name to `127.0.0.1`.
4. WSL documents that published container ports can fail in mirrored mode. If another device gets no answer while the service runs, put the proxy on `network_mode: host`.

Without mirrored mode (Windows Server): register with `-ForwardPorts`. The account then needs administrator rights, the app sees the Windows address instead of each user's, and only TCP passes.

## Setup order

1. Check: virtualization on, Windows build, network "Private", ports 80 and 443 free (`Get-NetTCPConnection -LocalPort 80,443 -State Listen`). Stop if PowerShell module logging covers `ScheduledTasks`: it would record the task password.
2. Turn on `VirtualMachinePlatform`, install a pinned WSL release (verify its hash), restart.
3. Create the account. Sign in as it once, before you add the deny rights: `wsl --import app <folder> <image.tar> --version 2`, write `.wslconfig` and `wsl.conf`, install Docker Engine, then deploy as on Linux (`server-setup.md`, app in `/srv/app`).
4. Add the account's rights (Local Security Policy, User Rights Assignment).
5. Copy `assets/windows/*.ps1` to `C:\Program Files\app\`, where only administrators can write.
6. As administrator: `register-startup.ps1 -Account app-svc`.
7. Set the power options, then run the acceptance test.

For an offline server, bring the WSL installer, the image with Docker already installed, and the release bundle.

## Acceptance test

Check from another device. Nobody signs in unless the step says so. Each step passes when the app answers within 5 minutes, earlier data is still there, and a new write succeeds.

1. Shut down fully, then power on.
2. Restart.
3. Cut the power, then power on (a test machine, with its data backed up).
4. Sign in with another account, work, sign out.
5. Shut down with Fast Startup on, then power on.
6. Run `wsl --update` while the app runs.
7. Leave it untouched for 4 days (past the 72-hour task default).
8. Let a real Windows Update restart happen.

Record the result of each. A step you did not run is "not run", never "passed".

## Backups and maintenance

1. The distribution is one virtual disk file. Send backups to another drive or machine.
2. To register the task again when nobody kept the account's password, set a new password on the account first.
3. `wsl --shutdown` stops the app until the task attaches again. Use a window.

| Symptom | Check |
|---|---|
| Task result `0x8007052F` or `0x80070569` | The account may not sign in for the task: "Log on as a batch job", then the deny rights |
| Stops after a while | Both idle timeouts, in the **account's** `.wslconfig`; the task is "Running" |
| Server answers, other devices do not | Network profile, both firewall rules, a changed PC address |
