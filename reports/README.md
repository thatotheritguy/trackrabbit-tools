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

If you use [Bitwarden Secrets Manager](https://bitwarden.com/products/secrets-manager/), `get_token.py --bws` stores the token there instead of on disk. It creates the secret `TRACKRABBIT_API_KEY` in the project you name, or updates it if it already exists, so rerunning never makes a duplicate. `--bws-key NAME` picks a different secret name. The tools then get the token from `bws run`, which sets `TRACKRABBIT_API_KEY` for them.

You need:
- Python 3 and the **`bws` CLI** on your PATH (only `get_token.py` has `--bws`; the no-Python scripts in `mac/`, `linux/` and `windows/` don't).
- **`BWS_ACCESS_TOKEN`** set to a machine-account access token with **write** access to the project.

| System | Install `bws` | Save the token | Run the tools | Tested |
|---|---|---|---|---|
| Windows | `winget install Bitwarden.BWS` | `py reports\get_token.py --bws <project-id>` | `bws run --project-id <project-id> -- py reports\pull.py --start 2026-01-01 --end 2027-01-01` | Yes, with a stand-in for `bws`; not yet against a real Bitwarden project |
| macOS | Download from [Bitwarden's releases](https://github.com/bitwarden/sdk-sm/releases) and put `bws` on your PATH | `python3 reports/get_token.py --bws <project-id>` | `bws run --project-id <project-id> -- python3 reports/pull.py --start 2026-01-01 --end 2027-01-01` | **Untested** |
| Linux | Download from [Bitwarden's releases](https://github.com/bitwarden/sdk-sm/releases) and put `bws` on your PATH | `python3 reports/get_token.py --bws <project-id>` | `bws run --project-id <project-id> -- python3 reports/pull.py --start 2026-01-01 --end 2027-01-01` | **Untested** |

Setting `BWS_ACCESS_TOKEN`: `export BWS_ACCESS_TOKEN=...` (macOS/Linux) or `$env:BWS_ACCESS_TOKEN = '...'` (PowerShell). Don't leave it in your shell history or a dotfile in plain text: load it from your OS keychain or keyring instead.

Notes:
- The token is never printed (the script captures `bws` output, which includes the value). But `bws` only accepts the value as a command-line argument, so it is briefly visible in the process list to admins on a shared machine.
- On macOS and Linux, `bws run` passes everything after `--` to `sh -c` as one string. Simple commands like the ones above work; for pipes or nested quotes, put the command in a script file and run that.
- Read the token through `bws run`, not `bws secret get`, which prints the value.
- The skill uses the same token: start `claude` under `bws run --project-id <project-id> -- claude` so `TRACKRABBIT_API_KEY` is set for the scripts it runs.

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
