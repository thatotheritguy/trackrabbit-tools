# linux

**New on Linux? Start with [GETTING_STARTED.md](GETTING_STARTED.md)**: a step-by-step setup guide.

Linux tooling for the Track Rabbit tools.

| Script | What it does |
| --- | --- |
| `get_token.sh` | Prompts for your Track Rabbit email and password, creates a personal API token named after the machine, and saves it in your desktop keyring through the Secret Service API (GNOME Keyring, KWallet, KeePassXC) as service `trackrabbit`, or with `--file` to `~/.config/trackrabbit/token` (chmod 600). Never prints the token. Needs bash, curl, and `secret-tool` for the keyring; reads JSON with jq or python3. |

```sh
bash linux/get_token.sh               # token goes in the keyring (default)
bash linux/get_token.sh --file        # token goes in ~/.config/trackrabbit/token instead (headless servers)
bash linux/get_token.sh --env dev2    # dev2 needs its own token
```

Install `secret-tool`: `sudo apt install libsecret-tools` (Debian/Ubuntu), `sudo dnf install libsecret` (Fedora), `sudo pacman -S libsecret` (Arch).

## Where the token is kept

The tools look for the token in this order: the `TRACKRABBIT_API_KEY` env var, the file `~/.config/trackrabbit/token`, then the keyring entry with service `trackrabbit`.

- **Keyring (default)**: encrypted, unlocked when you log in to your desktop. `pull.py` and `event_config.py` find it automatically. By hand: `secret-tool lookup service trackrabbit`. Remove it with `secret-tool clear service trackrabbit`.
- **File (`--file`)**: plaintext but chmod 600. Use it on headless servers and over SSH, where there is usually no unlocked keyring.
- **Bitwarden Secrets Manager**: `python3 reports/get_token.py --bws <project-id>`, then run the tools under `bws run`. See [reports/README.md](../reports/README.md#saving-the-token-to-bitwarden-secrets-manager). Tested on Linux. Using one token on several computers: see the same section.

Tokens are personal: each person runs `get_token.sh` with their own Track Rabbit login. Never share one. A token has the same rights as your login. If one leaks, delete it in Track Rabbit and run the script again.

Tested under bash against a mock Track Rabbit server and a stand-in for `secret-tool`. Not yet run on a real Linux desktop keyring.
