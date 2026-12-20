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

> **Don't run `get_token.py --bws` on a shared computer** (one where other people have their own logins, such as a shared server). `bws` only accepts the secret value as a command-line argument, so while it runs, other logged-in users can see your Track Rabbit token in the process list. Run it on your own computer; other machines can then read the secret with `bws run` safely.

| System | Install `bws` | Save the token | Run the tools | Tested |
|---|---|---|---|---|
| Windows | `winget install Bitwarden.BWS` | `py reports\get_token.py --bws <project-id>` | `bws run --project-id <project-id> -- py reports\pull.py --start 2026-01-01 --end 2027-01-01` | **Yes** |
| macOS | Download from [Bitwarden's releases](https://github.com/bitwarden/sdk-sm/releases) and put `bws` on your PATH | `python3 reports/get_token.py --bws <project-id>` | `bws run --project-id <project-id> -- python3 reports/pull.py --start 2026-01-01 --end 2027-01-01` | **Untested** |
| Linux | Download from [Bitwarden's releases](https://github.com/bitwarden/sdk-sm/releases) and put `bws` on your PATH | `python3 reports/get_token.py --bws <project-id>` | `bws run --project-id <project-id> -- python3 reports/pull.py --start 2026-01-01 --end 2027-01-01` | **Yes** |

Setting `BWS_ACCESS_TOKEN`: `export BWS_ACCESS_TOKEN=...` (macOS/Linux) or `$env:BWS_ACCESS_TOKEN = '...'` (PowerShell). Don't leave it in your shell history or a dotfile in plain text: load it from your OS keychain or keyring instead.

Notes:
- The token is never printed (the script captures `bws` output, which includes the value). But `bws` only accepts the value as a command-line argument, so it is briefly visible in the process list to admins on a shared machine.
- On macOS and Linux, `bws run` passes everything after `--` to `sh -c` as one string. Simple commands like the ones above work; for pipes or nested quotes, put the command in a script file and run that.
- Read the token through `bws run`, not `bws secret get`, which prints the value.
- The skill uses the same token: start `claude` under `bws run --project-id <project-id> -- claude` so `TRACKRABBIT_API_KEY` is set for the scripts it runs.

### Using the token on several computers

One token in Bitwarden can serve all your computers. Create it once, then point each computer at Bitwarden instead of making a new token per machine.

1. **On one computer**, create the token: `get_token.py --bws <project-id>` (as above).
2. **On each other computer**:
   - Install `bws` (table above) and Python 3.
   - Give it a `BWS_ACCESS_TOKEN`. Best practice: a separate Bitwarden **machine account per computer**, each with access to the project. Computers that only use the token need **read** access; only the one that runs `get_token.py --bws` needs **write**. A lost or retired computer is then cut off by revoking its own access token, without touching the others.
   - Store that access token in the computer's own password store (Keychain, Credential Manager, keyring), not in plain text.
   - Run the tools (or `claude`) under `bws run --project-id <project-id> -- ...`. **Don't** run `get_token` on these computers.
3. **To replace the token** (it leaked, or you want to rotate it): run `get_token.py --bws <project-id>` again on the computer with write access. It updates the same secret, and every computer gets the new token on its next run. Then delete the old token in Track Rabbit (it stays valid until you do).

The token is **personal**: it acts as your Track Rabbit login. Share it across your own computers only. Each person should keep their own token in their own Bitwarden project (or use a different `--bws-key` and map it to `TRACKRABBIT_API_KEY` when running).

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
