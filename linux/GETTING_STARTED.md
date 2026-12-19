# Getting started on Linux

This guide sets up the Track Rabbit tools on a Linux desktop (Ubuntu, Debian, Fedora, Arch, ...). You get the repo, save your Track Rabbit token in your desktop keyring, and check that everything works. It takes about 10 minutes.

Your organization's own procedures (how you build an event, your late-fee cutoff, and so on) work best as online documents the AI can read, such as Google Docs. The skill asks for their links the first time you use it. See [Keep your SOPs online](../README.md#keep-your-sops-in-online-docs-the-ai-can-read).

## What you need

- A Linux desktop with a keyring (GNOME Keyring or KWallet; most desktops have one). On a headless server, use `--file` in step 2.
- Your own **Track Rabbit login** with admin access to your organization.
- A **Track Rabbit plan that includes API access**. Check with your Track Rabbit account representative; they can also answer questions about the API.
- `curl`, `python3` (3.9 or newer) and `secret-tool`. Install whatever is missing:

  ```sh
  sudo apt install curl python3 libsecret-tools     # Debian/Ubuntu
  sudo dnf install curl python3 libsecret           # Fedora
  sudo pacman -S curl python libsecret              # Arch
  ```

## 1. Get the tools

```sh
git clone https://github.com/thatotheritguy/trackrabbit-tools.git
cd trackrabbit-tools
```

No git? Download https://github.com/thatotheritguy/trackrabbit-tools/archive/refs/heads/main.zip, unzip it, and `cd trackrabbit-tools-main`.

## 2. Save your Track Rabbit token (once per machine)

The tools sign in to Track Rabbit with a personal **API token**, not your password. This step creates one and stores it in your keyring:

```sh
bash linux/get_token.sh
```

- Type your Track Rabbit **email**, press Enter. Then type your **password**. Nothing appears while you type it; that's normal.
- You should see: `Saved token 'Track Rabbit tools (your-host)' (prefix ...) to the keyring (service trackrabbit)`.
- On a server with no keyring, run `bash linux/get_token.sh --file` instead.

The token belongs to you. Don't share it, and don't put it in email or chat. It can do anything your Track Rabbit login can. If you think it leaked, delete it in Track Rabbit and run the command again.

## 3. Check that it works

List your organization's events. This only reads from Track Rabbit; it never changes anything:

```sh
python3 .claude/skills/trackrabbit/scripts/event_config.py list
```

You should see your events with dates, IDs and names. If your login administers more than one organization, it lists them instead: add `--org <id>` (or set `TRACKRABBIT_ORG`).

## 4. Pull report data (optional)

```sh
python3 reports/pull.py --start 2026-01-01 --end 2027-01-01
```

The `--end` date is not included. Details: [reports/README.md](../reports/README.md). The output in `reports/data/` contains **registrants' names, emails, addresses and payments**: keep it local and delete it when you're done.

## 5. Use it with Claude Code (optional)

```sh
curl -fsSL https://claude.ai/install.sh | bash
cd trackrabbit-tools
claude
```

The first time, say **"set up the skill"**: Claude confirms your token and organization, asks for your SOP links and checks it can open them, then saves them in `~/.config/trackrabbit/org.md`. After that, ask things like "list our upcoming events". More prompts: [.claude/skills/trackrabbit/README.md](../.claude/skills/trackrabbit/README.md).

The skill is **read-only** by default and never publishes an event unless you tell it to.

## Getting updates

`git pull` (or download a fresh ZIP). Your token stays in the keyring and your org file stays in `~/.config/trackrabbit/`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `secret-tool not found` | Install it (see "What you need"), or use `--file`. |
| `Keyring save failed` | No unlocked keyring (common over SSH or on servers). Log in to the desktop session, or use `--file`. |
| `Login failed` | Check your Track Rabbit email and password at https://www.trackrabbit.com, then run step 2 again. |
| `No token` or `Token was not accepted` | Run step 2 again. |
| `Note: ~/.config/trackrabbit/token also exists...` | An older token file takes priority over the keyring. Delete it with `rm ~/.config/trackrabbit/token`. |

To remove the token from this machine: `secret-tool clear service trackrabbit`
