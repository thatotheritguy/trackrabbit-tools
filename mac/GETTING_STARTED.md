# Getting started on a Mac

This guide sets up the Track Rabbit tools on a Mac **without git**. You download the repo as a ZIP, save your Track Rabbit token in the Mac Keychain, and check that everything works. It takes about 15 minutes.

Your organization's own procedures (how you build an event, your late-fee cutoff, and so on) work best as online documents the AI can read, such as Google Docs. The skill asks for their links the first time you use it. See [Keep your SOPs online](../README.md#keep-your-sops-in-online-docs-the-ai-can-read).

## What you need

- A Mac running a recent macOS (12 Monterey or later).
- Your own **Track Rabbit login** with admin access to your organization.
- A **Track Rabbit plan that includes API access**. Check with your Track Rabbit account representative; they can also answer questions about the API.

## 1. Download the tools

1. In Safari or Chrome, open https://github.com/thatotheritguy/trackrabbit-tools
2. Click the green **Code** button and pick **Download ZIP**, or go straight to
   https://github.com/thatotheritguy/trackrabbit-tools/archive/refs/heads/main.zip
3. Open your **Downloads** folder and double-click the ZIP to unzip it. You get a folder named `trackrabbit-tools-main`.
4. Move that folder into your **Documents** folder. This guide assumes it ends up at `Documents/trackrabbit-tools-main`. If it has a different name, use that name in the commands below.

> The tools live partly in a folder called `.claude`, which Finder hides because its name starts with a dot. Press **Cmd + Shift + .** in Finder to show hidden files. You don't need to touch it.

## 2. Open Terminal in the folder

1. Press **Cmd + Space**, type `Terminal`, and press Return.
2. Type this and press Return:

   ```sh
   cd ~/Documents/trackrabbit-tools-main
   ```

Keep this Terminal window open for the next steps. Each command goes on one line; press Return after each.

## 3. Save your Track Rabbit token (once per Mac)

The tools sign in to Track Rabbit with a personal **API token**, not your password. This step creates one and stores it in your Mac's Keychain (encrypted, unlocked when you log in to the Mac):

```sh
bash mac/get_token.sh --keychain
```

- Type your Track Rabbit **email**, press Return. Then type your **password**. Nothing appears while you type the password; that's normal. Press Return.
- You should see: `Saved token 'Track Rabbit tools (your-mac)' (prefix ...) to the Keychain (service trackrabbit)`.
- If macOS asks whether `security` may access the Keychain, click **Allow** (or **Always Allow**).

The token belongs to you. Don't share it, and don't put it in email or chat. It can do anything your Track Rabbit login can. If you think it leaked, delete it in Track Rabbit and run the command above again.

## 4. Install Python (once per Mac)

The reporting and event-check tools are Python scripts. Check whether Python is there:

```sh
python3 --version
```

- If it prints `Python 3.9` or newer, go to step 5.
- If a window pops up offering to install the **command line developer tools**, click **Install** and wait for it to finish (a few minutes, about 1 GB). Then run `python3 --version` again.
- Alternatively, install Python from https://www.python.org/downloads/macos/.

## 5. Check that it works

List your organization's events. This only reads from Track Rabbit; it never changes anything:

```sh
python3 .claude/skills/trackrabbit/scripts/event_config.py list
```

You should see your events with dates, IDs and names. If your login administers more than one organization, it lists them instead: add `--org <id>` to the command (or set the `TRACKRABBIT_ORG` environment variable). To see how one event is set up, copy its ID from the list:

```sh
python3 .claude/skills/trackrabbit/scripts/event_config.py show <event-id>
```

## 6. Pull report data (optional)

To pull events, registrations, transactions and rosters into spreadsheets (CSV) for a date range:

```sh
python3 reports/pull.py --start 2026-01-01 --end 2027-01-01
```

The `--end` date is not included. Options and a description of every output table: [reports/README.md](../reports/README.md). The output goes to `reports/data/`. It contains **registrants' names, emails, addresses and payments**: keep it on your Mac, don't email or upload it, and delete it when you're done.

## 7. Use it with Claude Code (optional)

The `.claude` folder holds a Claude Code skill that knows Track Rabbit's API and reads your organization's SOPs.

Claude Code does **not** install Python. Do steps 3 and 4 first: the skill runs the same Python scripts and reads the same Keychain token.

1. Install Claude Code (see https://claude.com/claude-code). On a Mac, run:

   ```sh
   curl -fsSL https://claude.ai/install.sh | bash
   ```

2. Start it from inside the folder, so it picks up the skill:

   ```sh
   cd ~/Documents/trackrabbit-tools-main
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

Download a fresh ZIP (step 1) and replace the old `trackrabbit-tools-main` folder. Your token stays in the Keychain, so you don't need to redo step 3, and your org file (`~/.config/trackrabbit/org.md`, with your SOP links) is outside the folder, so it stays too. Move any `reports/data/` you still need out of the old folder first.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Permission denied` when running a script | Start the command with `bash` (for `.sh` files) or `python3` (for `.py` files), as shown above. |
| `No such file or directory` | You're not in the folder. Run `cd ~/Documents/trackrabbit-tools-main` (use your folder's name). |
| `Login failed` | Check your Track Rabbit email and password at https://www.trackrabbit.com, then run step 3 again. |
| `No token` or `Token was not accepted` | Run step 3 again. |
| `Note: ~/.config/trackrabbit/token also exists...` | An older token file takes priority over the Keychain. Delete it with `rm ~/.config/trackrabbit/token`. |
| `Keychain save failed` | Open the **Keychain Access** app, make sure the **login** keychain is unlocked, and run step 3 again. Or run `bash mac/get_token.sh` (without `--keychain`) to save the token to a file instead. |
| `python3` opens an install window every time | Let the command line developer tools install finish, or install Python from python.org (step 4). |

To remove the token from this Mac: `security delete-generic-password -s trackrabbit`
