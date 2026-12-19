# Getting started on a Windows PC

This guide sets up the Track Rabbit tools on Windows 10 or 11 **without git**. You download the repo as a ZIP, save your Track Rabbit token in Windows Credential Manager, and check that everything works. It takes about 15 minutes.

Your organization's own procedures (how you build an event, your late-fee cutoff, and so on) work best as online documents the AI can read, such as Google Docs. The skill asks for their links the first time you use it. See [Keep your SOPs online](../README.md#keep-your-sops-in-online-docs-the-ai-can-read).

## What you need

- A PC running Windows 10 or 11.
- Your own **Track Rabbit login** with admin access to your organization.
- A **Track Rabbit plan that includes API access**. Check with your Track Rabbit account representative; they can also answer questions about the API.

## 1. Download the tools

1. In Edge or Chrome, open https://github.com/thatotheritguy/trackrabbit-tools
2. Click the green **Code** button and pick **Download ZIP**, or go straight to
   https://github.com/thatotheritguy/trackrabbit-tools/archive/refs/heads/main.zip
3. Open your **Downloads** folder, right-click the ZIP and pick **Extract All...**, then **Extract**.
4. Inside the extracted files, find the folder that holds `README.md`, `mac` and `windows` (named `trackrabbit-tools-main`; Windows may wrap it in a second folder of the same name).
5. Move that folder into your user folder: in File Explorer, type `%USERPROFILE%` in the address bar and press Enter, then paste the folder there. This guide assumes it ends up at `C:\Users\<you>\trackrabbit-tools-main`. If it has a different name, use that name in the commands below.

> Don't put it in a OneDrive-synced folder (Documents and Desktop often are). The report data contains member details and shouldn't sync to the cloud.

## 2. Open PowerShell in the folder

1. Press the **Windows key**, type `PowerShell`, and press Enter. (Windows PowerShell is built in; you don't need to install anything.)
2. Type this and press Enter:

   ```powershell
   cd $HOME\trackrabbit-tools-main
   ```

Keep this PowerShell window open for the next steps. Each command goes on one line; press Enter after each.

## 3. Save your Track Rabbit token (once per PC)

The tools sign in to Track Rabbit with a personal **API token**, not your password. This step creates one and stores it in Windows Credential Manager (encrypted with your Windows login):

```powershell
powershell -ExecutionPolicy Bypass -File windows\get_token.ps1
```

- Type your Track Rabbit **email**, press Enter. Then type your **password**. Only asterisks appear while you type; that's normal. Press Enter.
- You should see: `Saved token 'Track Rabbit tools (YOUR-PC)' (prefix ...) to Windows Credential Manager (target trackrabbit)`.
- `-ExecutionPolicy Bypass` is needed because Windows blocks downloaded scripts by default. It only applies to this one command.

The token belongs to you. Don't share it, and don't put it in email or chat. It can do anything your Track Rabbit login can. If you think it leaked, delete it in Track Rabbit and run the command above again.

## 4. Install Python (once per PC)

The reporting and event-check tools are Python scripts. Check whether Python is there:

```powershell
py --version
```

- If it prints `Python 3.9` or newer, go to step 5.
- Otherwise install it with `winget install Python.Python.3.12`, or from https://www.python.org/downloads/windows/ (tick **Add python.exe to PATH** in the installer). Then close PowerShell, open a new one, `cd $HOME\trackrabbit-tools-main`, and run `py --version` again.
- Use `py` (or `python`), not `python3`. On Windows, `python3` often opens the Microsoft Store instead of running Python.

## 5. Check that it works

List your organization's events. This only reads from Track Rabbit; it never changes anything:

```powershell
py .claude\skills\trackrabbit\scripts\event_config.py list
```

You should see your events with dates, IDs and names. If your login administers more than one organization, it lists them instead: add `--org <id>` to the command (or set the `TRACKRABBIT_ORG` environment variable). To see how one event is set up, copy its ID from the list:

```powershell
py .claude\skills\trackrabbit\scripts\event_config.py show <event-id>
```

## 6. Pull report data (optional)

To pull events, registrations, transactions and rosters into spreadsheets (CSV) for a date range:

```powershell
py reports\pull.py --start 2026-01-01 --end 2027-01-01
```

The `--end` date is not included. Options and a description of every output table: [reports/README.md](../reports/README.md). The output goes to `reports\data\`. It contains **registrants' names, emails, addresses and payments**: keep it on your PC, don't email or upload it, and delete it when you're done.

## 7. Use it with Claude Code (optional)

The `.claude` folder holds a Claude Code skill that knows Track Rabbit's API and reads your organization's SOPs.

Claude Code does **not** install Python. Do steps 3 and 4 first: the skill runs the same Python scripts and reads the same Credential Manager token.

1. Install Claude Code (see https://claude.com/claude-code). Run this in PowerShell:

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

   Or with winget (no auto-update): `winget install Anthropic.ClaudeCode`

   **Git is optional.**
   - **Without git (simplest):** skip it. Claude Code runs its commands in PowerShell, and the Track Rabbit skill works the same way.
   - **With git:** install **Git for Windows** (https://git-scm.com/downloads/win) before or after Claude Code. Claude Code then also gets its Bash tool. Only worth it if you use Claude Code for other work or want to `git clone` instead of downloading the ZIP.

2. Start it from inside the folder, so it picks up the skill:

   ```powershell
   cd $HOME\trackrabbit-tools-main
   claude
   ```

3. The first time, say **"set up the skill"**: Claude confirms your token and organization, asks for your SOP links and saves them. After that, ask things like "list our upcoming events" or "check next month's race event against our SOP". More example prompts: [.claude/skills/trackrabbit/README.md](../.claude/skills/trackrabbit/README.md).

The skill is **read-only** by default. It won't change anything in Track Rabbit unless you explicitly ask for a specific change, and it never publishes an event unless you tell it to publish that event.

## Next steps

Setup is done. From here:

- **Reports:** [reports/README.md](../reports/README.md) explains `pull.py`, its options and every output table.
- **Claude Code skill:** [.claude/skills/trackrabbit/README.md](../.claude/skills/trackrabbit/README.md) has the ground rules and example prompts.
- **Procedures:** your own SOP documents. The skill asks for their links the first time and saves them in `~/.config/trackrabbit/org.md`.

## Getting updates

Download a fresh ZIP (step 1) and replace the old `trackrabbit-tools-main` folder. Your token stays in Credential Manager, so you don't need to redo step 3, and your org file (`~/.config/trackrabbit/org.md`, with your SOP links) is outside the folder, so it stays too. Move any `reports\data\` you still need out of the old folder first.

## Troubleshooting

| Problem | Fix |
|---|---|
| `running scripts is disabled on this system` | You left out `-ExecutionPolicy Bypass`. Use the exact command from step 3. |
| `cannot find path` or `can't open file` | You're not in the folder. Run `cd $HOME\trackrabbit-tools-main` (use your folder's name). |
| `python3` opens the Microsoft Store | Use `py` instead, as shown above. |
| `py` is not recognized | Python isn't installed, or PowerShell was open during the install. Do step 4, then open a new PowerShell window. |
| `Login failed` | Check your Track Rabbit email and password at https://www.trackrabbit.com, then run step 3 again. |
| `No token` or `Token was not accepted` | Run step 3 again. |
| `Note: ...\.config\trackrabbit\token also exists...` | An older token file takes priority over Credential Manager. Delete it with `Remove-Item $HOME\.config\trackrabbit\token`. |

To see the saved token entry: `cmdkey /list:trackrabbit` (it doesn't show the token itself). To remove it from this PC: `cmdkey /delete:trackrabbit`
