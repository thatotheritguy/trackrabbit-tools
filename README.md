# trackrabbit-tools

AI and reporting tools for organizations that run events on [Track Rabbit](https://www.trackrabbit.com): a Claude Code skill that understands the Track Rabbit API and follows **your organization's own SOPs**, read-only scripts to inspect event setups and pull registration data, and token setup for Mac, Windows and Linux.

Unofficial community project, not affiliated with or endorsed by Track Rabbit.

**Track Rabbit plan required.** These tools use the Track Rabbit API, and API access depends on your organization's Track Rabbit plan. Check with your Track Rabbit account representative that your plan includes API access, and ask them about the API itself: what's supported, usage limits, and what you may change through it.

Built with AI: the code and docs were written with [Claude Code](https://claude.com/claude-code) (Anthropic's Claude), directed and tested by a human against a real Track Rabbit organization. Review the scripts before you run them, as you would any code from the internet.

| Folder | What it does |
| --- | --- |
| [`.claude/skills/trackrabbit/`](.claude/skills/trackrabbit/README.md) | Claude Code skill: Track Rabbit API map, read-only rules, and hooks that ask for and read your SOP documents. `event_config.py` shows any event's setup |
| [`reports/`](reports/README.md) | `pull.py`: pulls an organization's events, reports and rosters into CSV + SQLite. `get_token.py`: token setup with Python |
| [`mac/`](mac/README.md) | `get_token.sh` (bash + curl token setup, Keychain support) and a step-by-step Mac guide |
| [`windows/`](windows/README.md) | `get_token.ps1` (PowerShell token setup, Credential Manager) and a step-by-step Windows guide |
| [`linux/`](linux/README.md) | `get_token.sh` (bash + curl token setup, desktop keyring via Secret Service) and a step-by-step Linux guide |
| [`AGENTS.md`](AGENTS.md) | Pointer for other AI coding agents (Codex, Cursor, Copilot, ...) |

## Quick start

You need a Track Rabbit admin login on a plan with API access, Python 3, and [Claude Code](https://claude.com/claude-code) (Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`; Mac/Linux: `curl -fsSL https://claude.ai/install.sh | bash`).

1. **Get it:** `git clone https://github.com/thatotheritguy/trackrabbit-tools.git`, or download the [ZIP](https://github.com/thatotheritguy/trackrabbit-tools/archive/refs/heads/main.zip) and unzip it (folder `trackrabbit-tools-main`).
2. **Open it:** `cd trackrabbit-tools`, then run `claude`.
3. **Say "set up this skill".** Claude walks you through your token (you type your password in your own terminal, never in the chat), your organization, and your SOP links. Then try "list our upcoming events".

Update with `git pull` (or a fresh ZIP). Prefer doing it by hand? Step-by-step guides: [Windows](windows/GETTING_STARTED.md), [Mac](mac/GETTING_STARTED.md), [Linux](linux/GETTING_STARTED.md). Tested on Windows 11 and Linux; macOS not yet.

Always start `claude` from the repo root, and don't copy the skill into `~/.claude/skills`: its scripts use paths relative to this repo. Example prompts and ground rules: [skill README](.claude/skills/trackrabbit/README.md).

## Keep your SOPs in online docs the AI can read

The skill knows Track Rabbit, not how **your** organization runs it: how you name and build events, your fees and late-fee cutoff, who gets credits, how you handle licenses and memberships. That comes from your SOPs (standard operating procedures).

**Recommended:** keep your SOPs for event setup and other Track Rabbit procedures in online documents the AI can read, such as Google Docs or Word files in SharePoint/OneDrive (Microsoft 365), and use an AI tool that can open them.

- The first time you use the skill, it asks for links to your SOP documents and offers to save them in `~/.config/trackrabbit/org.md` (template: [org.example.md](.claude/skills/trackrabbit/org.example.md)). That file is outside the repo, so updates don't wipe it.
- It reads each document once and keeps a condensed **digest** in `~/.config/trackrabbit/sop-cache/`. On later tasks it only checks each doc's last-modified time (a small, cheap call) and re-reads a doc only when it has changed, or when the digest is older than 30 days. Changes to your SOPs are still picked up, without paying to re-read unchanged docs every session. Say "refresh our SOPs" to force a full re-read.
- When it uses an SOP, it cites the doc and section for each step, so you can see what came from your SOP and what didn't.
- **Claude Code:** connect **Google Drive** or **Microsoft 365** at claude.ai (**Settings > Connectors**), signed in with the same Claude account you use for Claude Code. Claude Code then has the connector too.
- **Microsoft 365:** shared SOPs in your organization's SharePoint need a work or school Microsoft account; a personal Microsoft account only reaches its own OneDrive. Paste the normal SharePoint/OneDrive link; Claude finds the file by name once and remembers it.
- **ChatGPT:** connect Google Drive in ChatGPT's connector settings, if your plan has it.
- The Google or Microsoft account you connect needs at least view access to the SOP docs.
- No online SOPs? The skill still works from the API and what you tell it, and it says so when it's missing a procedure instead of guessing.

## Safety defaults

- **Read-only.** The skill and scripts only send GET requests unless you explicitly ask for a specific change.
- **Nothing gets published** unless you tell it to publish that event. New events are created unpublished.
- **Your token stays on your machine** (Keychain, Credential Manager, Linux keyring or a local file), or in your Bitwarden Secrets Manager (`reports/get_token.py --bws <project-id>`; see [reports/README.md](reports/README.md#saving-the-token-to-bitwarden-secrets-manager), tested on Windows and Linux, not yet macOS; one token can serve all your computers). You type your Track Rabbit password into the token script yourself, never into the AI.
- **Pulled data is personal data.** Rosters and reports contain names, emails, addresses and payments. They go to `reports/data/`, which git ignores. Don't share them.

The Track Rabbit API is broader than what Track Rabbit documents for organizations. Check with your Track Rabbit account representative before using write endpoints on your live organization.

## Using it with ChatGPT

### Option 1: Codex (live data, closest to Claude Code)

Codex is OpenAI's coding agent, included with ChatGPT plans. It reads [`AGENTS.md`](AGENTS.md), which points it to the skill and its rules.

1. Get the repo (Quick start step 1) and save your token: `python3 reports/get_token.py` (Windows: `py reports\get_token.py`), or your system's `get_token` script.
2. Install the Codex CLI: `npm install -g @openai/codex`, then sign in with your ChatGPT account.
3. Run `codex` from the repo root and use the same prompts as in the [skill README](.claude/skills/trackrabbit/README.md).

### Option 2: a ChatGPT Project (no live data)

Good for questions about your SOPs and reviewing event setups you paste in. ChatGPT on the web can't run the scripts or reach Track Rabbit.

1. Create a ChatGPT **Project** (or custom GPT) and connect Google Drive so it can read your SOP docs.
2. Upload `.claude/skills/trackrabbit/SKILL.md` and `references/api.md`, plus your filled-in `org.md`.
3. Instructions: "Follow SKILL.md. You can't reach Track Rabbit, so answer from my SOP documents and give click-path steps for the Track Rabbit website."
4. To review a real event, run `python3 .claude/skills/trackrabbit/scripts/event_config.py show <event-id>` on your computer and paste the output.

Never paste your Track Rabbit token or password into ChatGPT, and never upload anything from `reports/data/`.

## License

[Apache License 2.0](LICENSE). You're free to use, modify and share this, including in forks and your own projects, as long as you keep the attribution: include the [NOTICE](NOTICE) file (credit to [thatotheritguy](https://github.com/thatotheritguy) and a link to this repo) with any copy or derivative you distribute, and mark files you changed.

Releases before 2026-12-19 (commit `b974c3b` and earlier) were published under the MIT License.
