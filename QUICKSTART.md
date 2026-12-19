# Quick start

About 10 minutes. Claude does most of the setup for you. You need:

- A **Track Rabbit login** with admin access to your organization.
- A **Claude** account (for Claude Code).
- Ideally, your organization's **SOPs in online docs** (Google Docs works best). Not required.

Tested end to end on **Windows 11** and **Linux** (2026-12-19). **macOS: not tested yet**; the steps are the same, and the full [Mac guide](mac/GETTING_STARTED.md) covers it.

## 1. Get the tools

Download the [ZIP](https://github.com/thatotheritguy/trackrabbit-tools/archive/refs/heads/main.zip) and unzip it (you get a `trackrabbit-tools-main` folder), or:

```sh
git clone https://github.com/thatotheritguy/trackrabbit-tools.git
```

## 2. Install Claude Code

| System | Command |
|---|---|
| Windows (PowerShell) | `irm https://claude.ai/install.ps1 \| iex` |
| macOS / Linux | `curl -fsSL https://claude.ai/install.sh \| bash` |

If your SOPs are in Google Docs: connect **Google Drive** at claude.ai under **Settings > Connectors**, signed in with the same Claude account.

## 3. Start Claude in the folder

| System | Command |
|---|---|
| Windows (PowerShell) | `cd $HOME\Downloads\trackrabbit-tools-main; claude` (use wherever you put the folder) |
| macOS / Linux | `cd ~/Downloads/trackrabbit-tools-main && claude` (or `cd trackrabbit-tools` for a git clone) |

## 4. Say "set up the skill"

Claude walks you through it, one step at a time:

1. **Python**: checks it's installed and tells you how to install it if not.
2. **Token**: if you don't have one yet, Claude gives you one command to run in a **separate terminal window**. You type your Track Rabbit email and password there, never in the chat. It saves a personal API token in your system's password store:

   | System | Command (run in the tools folder) |
   |---|---|
   | Windows | `powershell -ExecutionPolicy Bypass -File windows\get_token.ps1` |
   | macOS | `bash mac/get_token.sh --keychain` |
   | Linux | `bash linux/get_token.sh` (server without a desktop keyring: add `--file`) |

   Tell Claude when it's done; it checks the token works.
3. **Organization**: Claude finds the organization(s) your login administers, confirms which one, and shows your upcoming events.
4. **SOPs**: paste links to your SOP documents. Claude opens each one to confirm it can read it. If a Google Doc won't open, it tells you how to connect Google Drive or fix sharing.
5. **Rules**: Claude explains the defaults (read-only, never publishes without your say-so) and asks if you want anything different.
6. **Save**: Claude shows your org file and saves it to `~/.config/trackrabbit/org.md` when you agree. It lives outside the tools folder, so updates don't wipe it.

## 5. Use it

Try:

- "List our upcoming events."
- "How many registrations does our next event have, by run group?"
- "Check next month's event against our SOP."

More prompts: [skill README](.claude/skills/trackrabbit/README.md). Step-by-step guides without Claude: [Windows](windows/GETTING_STARTED.md), [Mac](mac/GETTING_STARTED.md), [Linux](linux/GETTING_STARTED.md).

## If something goes wrong

| Problem | Fix |
|---|---|
| Windows: `running scripts is disabled` | Use the exact token command above, with `-ExecutionPolicy Bypass`. |
| Linux: `secret-tool not found` | `sudo apt install libsecret-tools` (Debian/Ubuntu) or `sudo dnf install libsecret` (Fedora), or add `--file`. |
| `Login failed` | Check your email and password at https://www.trackrabbit.com and run the token command again. |
| Claude can't open your SOP doc | Connect Google Drive (step 2), restart Claude Code, and make sure that Google account can view the doc. |
| Start over | Delete `~/.config/trackrabbit/org.md` and say "set up the skill" again. |
