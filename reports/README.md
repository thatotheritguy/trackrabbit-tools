# trackrabbit-reports

Pulls an organization's Track Rabbit event data into CSV + SQLite for reporting.
Endpoint map: [../.claude/skills/trackrabbit/references/api.md](../.claude/skills/trackrabbit/references/api.md) (from the public Swagger spec).

```sh
# token: TRACKRABBIT_API_KEY env var, the file ~/.config/trackrabbit/token (chmod 600), the macOS Keychain or Windows Credential Manager (service/target "trackrabbit")
./pull.py --start 2026-01-01 --end 2027-01-01   # end is exclusive; --org <uuid> if you administer more than one org
```

## Getting a token

Run once per machine. It prompts for your Track Rabbit email and password, creates a personal API token named after the machine, and saves it to `~/.config/trackrabbit/token` (chmod 600) without printing it.

```sh
./get_token.py
```

On a Mac, or without Python, use [`../mac/get_token.sh`](../mac/README.md) instead.

## Saving the token to Bitwarden Secrets Manager

If you use [Bitwarden Secrets Manager](https://bitwarden.com/products/secrets-manager/), store the token there instead of in a file:

```sh
export BWS_ACCESS_TOKEN=...            # machine account with write access to the project
./get_token.py --bws <project-id>      # creates (or updates) the secret TRACKRABBIT_API_KEY
bws run --project-id <project-id> -- python pull.py --start 2026-01-01 --end 2027-01-01
```

Needs the `bws` CLI. `--bws-key NAME` picks a different secret name. Rerunning updates the existing secret instead of making a duplicate. The token is never printed, but `bws` only accepts it as a command-line argument, so it is briefly visible in the process list to admins on a shared machine.

## Output

Output goes to `data/<org>_<start>_<end>/`:

| Table | Source | Grain |
|---|---|---|
| events | `Organization/manage/{id}/events/{past,ongoing,upcoming,cancelled}` | one row per event starting in range |
| report_registration_count | `report/event/registrationCount` | paid registrations per event |
| report_rungroup_count | `report/rungroupCount` | registrations per run group |
| report_transactions | `report/transactions` | one row per Capture/Refund; net = amount − refunds − fees |
| report_registrants | `report/registrants` | one row per registrant (firstEvent, attendanceStatus) |
| report_attendance | `report/attendance` | attendance export |
| report_membership_transactions | `report/membershipTransactions` | membership payments |
| event_details | `Event/{id}` | one row per event (full detail) |
| run_groups | `Event/{id}/runGroups` | one row per run group; maxRegistrations 0 = uncapped |
| roster | `Event/manage/{id}/registeredDrivers` | one row per registered driver, **includes cancelled** (`isCancelled`) |

Every table is also in `trackrabbit.db`, and every raw response is saved under `raw/`.
List fields become `a; b` strings; nested objects are stored as JSON text.
Use `--skip-rosters` for a quick report-only pull, and `--env dev2` (with a dev2 token) to pull from dev2.
