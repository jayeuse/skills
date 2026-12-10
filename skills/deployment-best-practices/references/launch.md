# First launch

For a new system, a new server, or a new client. Answer every row with evidence (command output, a file, a name), not "yes".

| Area | Evidence needed |
|---|---|
| Owner | Who is responsible for the running system, and who is called when it is down |
| Access | Who can sign in to the server, and how |
| HTTPS | A valid certificate on the real name, seen from a user's device |
| Authentication | Real sign-in; no placeholder user or default password; another user's data is refused |
| Exposure | A port check from another machine shows only the intended ports |
| Settings | Every variable set; secrets generated for this installation |
| Data | Real or realistic data loaded; migration time measured |
| Backup | A backup restored into an empty database (`restore-test.sh`), and a copy off the server |
| Rollback | A previous release is available; rollback tried once |
| Reboot | Server restarted; the app returned with nobody signed in |
| Monitoring | A deliberate stop raised an alert that a person received |
| Limits | Expected users and data size tried; timeouts on outbound calls; lists paginated |
| Support | Notes say where logs are, how to restart, and how to collect a support bundle |

## Decision

State exactly one:

- **Go:** every row has evidence.
- **Go with accepted gaps:** each gap has an owner and a date, and the responsible person accepts it by name. An agent cannot accept a gap.
- **No-go:** a gap in authentication, backup, or rollback, or an exposed secret.

   Wrong: "Production ready, all checks look fine."
   Correct: "No-go: no restore has been tried. The other rows and their evidence follow."

## Day one

Watch errors, disk, and sign-ins during the first working day. Check that the first scheduled backup ran and left the server.
