# windows

**New on Windows? Start with [GETTING_STARTED.md](GETTING_STARTED.md)**: a step-by-step setup guide that doesn't need git.

Windows tooling for the Track Rabbit tools. Runs on stock Windows PowerShell 5.1 (Windows 10/11) and PowerShell 7.

**After setup, the real tools are elsewhere:**
- **Reports:** [reports/README.md](../reports/README.md).
- **Claude Code skill:** [.claude/skills/trackrabbit/README.md](../.claude/skills/trackrabbit/README.md).

| Script | What it does |
| --- | --- |
| `get_token.ps1` | Prompts for your Track Rabbit email and password, creates a personal API token named after the machine, and saves it in Windows Credential Manager (generic credential `trackrabbit`), or with `-File` to `%USERPROFILE%\.config\trackrabbit\token`, without printing it. `pull.py` and the skill's `event_config.py` read the token from there. PowerShell version of `../mac/get_token.sh` and `../reports/get_token.py`; no Python needed. |

From the repo root:

```powershell
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1          # token goes in Credential Manager (default)
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1 -File    # token goes in %USERPROFILE%\.config\trackrabbit\token instead
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1 -Env dev2   # dev2 needs its own token
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1 -Name "My laptop"
```

`-ExecutionPolicy Bypass` is needed because Windows blocks unsigned scripts by default, and files from the ZIP download are marked as coming from the internet.

## Where the token is kept

The tools look for the token in this order: the `TRACKRABBIT_API_KEY` env var, the file `%USERPROFILE%\.config\trackrabbit\token`, then the Credential Manager entry `trackrabbit`.

- **Credential Manager (default)**: encrypted with your Windows login, stored for this PC only. `pull.py` and `event_config.py` find it automatically. See it in Control Panel > Credential Manager > Windows Credentials > Generic, or `cmdkey /list:trackrabbit`. Remove it with `cmdkey /delete:trackrabbit`.
- **File (`-File`)**: plaintext, inside your user profile, which only your account (and administrators) can read. Fine on a laptop with BitLocker.
- **Bitwarden Secrets Manager**: `py reports\get_token.py --bws <project-id>`, then run the tools under `bws run`. See [reports/README.md](../reports/README.md#saving-the-token-to-bitwarden-secrets-manager). Tested on Windows. Using one token on several computers: see the same section.
- **Your own password manager**: set `TRACKRABBIT_API_KEY` from it when you run the tools, e.g. `$env:TRACKRABBIT_API_KEY = (bw get password "Track Rabbit token")`.

Tokens are personal: each person runs `get_token.ps1` with their own Track Rabbit login. Never share one. A token has the same rights as your login. If one leaks, delete it in Track Rabbit and run the script again.

## Python on Windows

`pull.py` and `event_config.py` need Python 3 (stdlib only). Install it from python.org or `winget install Python.Python.3.12`, then run the tools with `py` or `python`. Plain `python3` on Windows often opens the Microsoft Store instead.

Tested against a mock Track Rabbit server under Windows PowerShell 5.1 and PowerShell 7 (login, cookie, non-ASCII password, Credential Manager and file tokens read back by `pull.load_token()`). Not yet run against the live API.
