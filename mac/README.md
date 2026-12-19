# mac

**New on a Mac? Start with [GETTING_STARTED.md](GETTING_STARTED.md)**: a step-by-step setup guide that doesn't need git.

macOS tooling for the Track Rabbit tools. Everything here works on a stock Mac (bash 3.2, curl, plutil). On Linux, use [`../linux/`](../linux/README.md) instead (desktop keyring support).

**After setup, the real tools are elsewhere:**
- **Reports:** [reports/README.md](../reports/README.md). `pull.py` pulls events, registrations, transactions and rosters into CSV and SQLite.
- **Claude Code skill:** [.claude/skills/trackrabbit/README.md](../.claude/skills/trackrabbit/README.md). Example prompts for building, checking and fixing events against the SOP, plus `event_config.py` to inspect any event's setup.

| Script | What it does |
| --- | --- |
| `get_token.sh` | Prompts for your Track Rabbit email and password, creates a personal API token named after the machine, and saves it to `~/.config/trackrabbit/token` (chmod 600) without printing it. `pull.py` and the skill's `event_config.py` read the token from there. Bash version of `../reports/get_token.py`; it reads JSON with jq, plutil or python3, whichever exists. |

```sh
./mac/get_token.sh --keychain      # recommended on a Mac: token goes in the login Keychain
./mac/get_token.sh                 # token goes in ~/.config/trackrabbit/token instead
./mac/get_token.sh --env dev2      # dev2 needs its own token
```

## Where the token is kept

The tools look for the token in this order: the `TRACKRABBIT_API_KEY` env var, the file `~/.config/trackrabbit/token`, then (macOS) the Keychain item with service `trackrabbit`.

- **Keychain (`--keychain`)**: encrypted and unlocked when you log in. `pull.py` and `event_config.py` find it automatically. To use it by hand: `TRACKRABBIT_API_KEY=$(security find-generic-password -s trackrabbit -w) …`. Remove it with `security delete-generic-password -s trackrabbit`.
- **File**: plaintext but chmod 600 (only your user can read it). Fine on a laptop with FileVault.
- **Bitwarden Secrets Manager**: `python3 reports/get_token.py --bws <project-id>`, then run the tools under `bws run`. See [reports/README.md](../reports/README.md#saving-the-token-to-bitwarden-secrets-manager). **Untested on macOS.**
- **Your own password manager** (1Password `op read`, Bitwarden `bw get password`, ...): set `TRACKRABBIT_API_KEY` from it when you run the tools.

Tokens are personal: each person runs `get_token.sh` with their own Track Rabbit login. Never share one. A token has the same rights as your login. If one leaks, delete it in Track Rabbit and run `get_token.sh` again.

## Python on a Mac

`pull.py` and `event_config.py` need `python3`. Macs get Python 3.9 from the Xcode Command Line Tools (`xcode-select --install`; already installed if `git` works). The scripts are checked to parse on 3.9, and they use only the standard library.

Tested on Linux, including runs against a mock Track Rabbit server and a stand-in for `security`. The plutil and real Keychain paths have not been run on a real Mac yet.
