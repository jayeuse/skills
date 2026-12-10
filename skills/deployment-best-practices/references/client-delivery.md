# Software installed for clients

For when the client owns the server. You may have no access when it breaks. Also check how database migrations run on software installed at customers.

## One product, many installations

1. One codebase and one set of images for all clients. Differences are settings, never a branch per client.

   Wrong: a `client-a` branch, with hand edits on their server
   Correct: the same images, with their name and feature settings in their `.env`

2. Keep a register outside the client's server: client, installed version and SHA, date, server type (Linux, Windows with WSL, native), address, access method, backup location, contact.
3. Give each release a version people can say (`2027.03.1`) as a git tag on the built commit. The SHA stays the image tag.
4. Upgrades must work from every version still installed. Test from the oldest, with data. If a version cannot be skipped, make the script refuse with a clear message.
5. Each client gets their own secrets.

## Delivering a release

| Server reaches the registry | Server cannot |
|---|---|
| Send that version's config files, then `bash deploy.sh <sha>` | `bundle.sh` on your side, move one file, load, deploy |

1. Do not leave your source repository or a shared registry token on a client server unless the contract says so. A read-only token per client can be revoked alone.
2. Verify the checksums before loading.
3. Agree on a window, take a backup, and leave only after a user has checked the main flow.

## Handover document

Give the client, in plain language: the address; how to see that it is up; how to restart it; where backups are and who copies them; what you need when they report a problem; who updates the operating system; what you do not support. No passwords in it; hand those over separately.

## Support without access

1. Ask them to run `bash support.sh` (Compose). It collects the version, container state, migration revision, disk, memory, release history, and recent logs. It leaves out `.env`.
2. Logs can hold personal data. The client reviews the file before sending it, and you delete it when the case closes.

   Wrong: "send us your `.env` and the output of `docker compose config`" (both contain the passwords)
   Correct: `bash support.sh`
