---
name: trackrabbit
description: Help an organization run Track Rabbit (motorsport event registration) - event setup and review, registration counts and rosters, dated changes like late-fee cutoffs, reports - using read-only API tools and the organization's own SOP documents. Use for any question or task about the user's Track Rabbit organization, its events, registrations, or its Track Rabbit procedures.
---

# Track Rabbit

This skill works for any Track Rabbit organization. It knows the API and has read-only tools. **How your organization does things comes from your own SOP documents**, which the user links in the org file below.

## Step 0: load the org file (every task)

Read `~/.config/trackrabbit/org.md` (on Windows `%USERPROFILE%\.config\trackrabbit\org.md`). It lives outside the repo so it survives updates. Its format is [org.example.md](org.example.md).

- **File missing, or the user asks to set up ("set up this skill", "setup", "get started") or says it's their first time:** run **First-time setup** below before the task.
- **File present but no SOP links:** ask once per task for SOP links (setup step 5), then continue. If they have none, continue without and say so.

## First-time setup

Walk the user through these in order. One step at a time: say what the step is for, do or ask for it, confirm it worked, then move on. Skip any step that's already done. Keep it plain; the user may not be technical.

1. **Python.** Run `python3 --version` (Windows: `py --version`). Needs 3.9 or newer. If missing, give the install for their OS: macOS `xcode-select --install` or python.org; Windows `winget install Python.Python.3.12` (then use `py`, not `python3`); Linux `sudo apt install python3` / `sudo dnf install python3`. If they just installed it, they may need to restart Claude Code.

2. **Token check.** Run `python3 .claude/skills/trackrabbit/scripts/event_config.py orgs` (Windows: `py` instead of `python3`). It prints only organization ids and names, never the token.
   - Lists organizations: the token works. Go to step 4.
   - `No token`: go to step 3.
   - `Token was not accepted`: the saved token is wrong or deleted in Track Rabbit. Go to step 3 to make a new one.

3. **Where to keep the token.** Ask the user which they want, in plain words:
   - **This computer only (recommended for most people):** the token is stored in the computer's own password store (Keychain, Credential Manager, Linux keyring). Nothing else to install.
   - **Bitwarden Secrets Manager:** one token shared by all their computers, kept in their Bitwarden project. For people who already use Bitwarden Secrets Manager or run the tools on several computers. Needs the `bws` CLI and a machine-account access token.

   If they're unsure, suggest "this computer only". Either way, the user runs the token command **themselves, in a separate terminal window** opened in the repo folder, because it asks for their Track Rabbit password. Never ask for the password, never run it for them, never have them paste the token or any access token into chat. Explain: it logs in once, creates a personal API token named after the computer, and stores it; the password isn't kept.

   **This computer only:** give the one command for their system:
   - macOS: `bash mac/get_token.sh --keychain`
   - Windows: `powershell -ExecutionPolicy Bypass -File windows\get_token.ps1`
   - Linux desktop: `bash linux/get_token.sh` (needs `secret-tool`; on a server without a keyring add `--file`)

   When they say it's done, run step 2 again.

   **Bitwarden Secrets Manager:** ask: **new setup** (no Track Rabbit token in Bitwarden yet) or **reuse** one already set up (the token is in Bitwarden from another computer)?
   - **Reuse:** don't create a new one (that would replace the token for every computer and leave the old one active in Track Rabbit). Check `bws --version`; if missing, point them to the install row for their system in [reports/README.md](../../../reports/README.md#saving-the-token-to-bitwarden-secrets-manager). This computer needs a `BWS_ACCESS_TOKEN`, ideally its own machine account with read access to the project.
   - **New setup:** check `bws --version`, and that `BWS_ACCESS_TOKEN` is set without printing it: `python3 -c "import os; print(bool(os.environ.get('BWS_ACCESS_TOKEN')))"` (Windows: `py`). It needs write access to the project. Ask for the project ID (`bws project list` shows names and IDs). Then the user runs, in their separate terminal where `BWS_ACCESS_TOKEN` is set: `python3 reports/get_token.py --bws <project-id>` (Windows: `py reports\get_token.py --bws <project-id>`).
   - Both: the user then quits Claude Code and restarts it as `bws run --project-id <project-id> -- claude`, so the token reaches the scripts. After the restart, run step 2 again. Mention the "Using the token on several computers" section of reports/README.md for their other machines.

4. **Organization.** From the `orgs` list: if their login administers one organization, confirm it by name; if several, ask which. Ask for a short name to use for it. Then run `scripts/event_config.py list --org <id>` and show the next few upcoming events so they can see it working.

5. **SOP documents.** Explain that the skill knows Track Rabbit, not how *their* organization runs it, and that it follows their SOPs. Ask for links to whatever they have: event setup (race weekends, volunteer sign-ups, schools, license, membership), the late-fee cutoff and other dated changes, rosters/credits/refunds, anything else. Online docs the AI can read work best (Google Docs, Word files in SharePoint/OneDrive, web pages), because the live version is read every time.
   - **Open each link now** and confirm by its title, then read it once and write its digest (Step 1). Tell them later tasks use the digest and only re-read a doc when it has changed.
   - Google Doc won't open: Google Drive isn't connected or their account lacks access. Tell them to connect Google Drive at claude.ai **Settings > Connectors** (same Claude account), restart Claude Code, and make sure the Google account they connected can view the doc. Retry after.
   - Microsoft 365 (SharePoint/OneDrive/Word Online link) won't open: Microsoft 365 isn't connected or their account lacks access. Tell them to connect **Microsoft 365** at claude.ai **Settings > Connectors** (same Claude account) with the Microsoft account that can open the file, restart Claude Code, then retry. Shared SOPs usually live in the organization's SharePoint, which needs a work or school account; a personal Microsoft account only reaches its own OneDrive.
   - None yet: fine. Say the skill will work from the API and what they tell it, and will ask rather than guess procedures. Suggest writing their SOPs into a Google Doc later.

6. **Rules (optional).** Tell them the defaults: read-only, nothing published unless they say so, only events Claude created get edited. Ask if they want anything different for their org; most people keep the defaults.

7. **Save.** Show the org file you'll write (from org.example.md: name, org id, SOP links with what each covers, rules) and write it to `~/.config/trackrabbit/org.md` once they agree.

8. **Done.** Summarize what's set up and suggest a first prompt, e.g. "list our upcoming events" or "check next month's event against our SOP".

## Step 1: SOPs - local digest, refreshed when the doc changes

Reading every SOP in full on every task is slow and costly, so keep a **digest** of each one locally and re-read a doc only when it has changed.

**Digest files:** `~/.config/trackrabbit/sop-cache/<short-name>.md`, one per SOP link in the org file. Each starts with:

```
Source: <url as the user gave it>
URI: <Microsoft 365 connector uri (file:///<driveId>/<itemId>), Microsoft 365 docs only>
Title: <doc title>
Doc modified: <Drive modifiedTime, Microsoft 365 lastModifiedDateTime, or "n/a" for web pages>
Digested: <YYYY-MM-DD>
```

The body is a condensed copy that keeps **every section heading** (for citations), every procedure step and click-path, all dates, fees, deadlines and rules, and **standard text blocks verbatim** (wording that gets pasted into events). Leave out tables of contents, screenshots and old revision history.

**For any procedural task** (building, reviewing or changing an event, dated changes, credits, licenses, ...):

1. For each SOP, check whether it changed:
   - **Google Docs/Drive:** Drive `get_file_metadata` with `excludeContentSnippets: true` (without it the call returns a large content snippet). Compare `modifiedTime` with the digest's `Doc modified`.
   - **Microsoft 365 (SharePoint, OneDrive, Word/PDF files):** the connector can't open web links (`https://...sharepoint.com/...`, `onedrive.live.com`, `1drv.ms`) directly. The first time, find the file with `sharepoint_search` using its file name as the query (narrow with `folderName` or `fileType` if needed), confirm the match with the user, and save its `uri` in the digest's `URI` line. To check for changes, run `sharepoint_search` for the exact file name (`limit` 5) and compare the matching `uri`'s `lastModifiedDateTime` with `Doc modified`; search results carry metadata only, not the whole file. If the uri no longer turns up (renamed or moved), search again and ask the user.
   - **Web pages:** no modified time; treat the digest as stale once it's older than the max age.
2. **Unchanged** and the digest is younger than the max age (org file `SOP cache max age`, default 30 days): use the digest. Don't re-read the doc.
3. **Changed, missing, or too old:** read the whole doc (Drive `read_file_content`; Microsoft 365: `read_resource` on the saved `URI`, following its `startPage` footer until the last page; web pages: fetch), rewrite the digest, and tell the user: "<doc> changed since <old date>; refreshed", with a one-line summary of what changed.
4. **Exact wording** needed (copying text into an event) and the digest doesn't have that block verbatim: read that part of the doc live.
5. "Refresh our SOPs" (or similar): re-read every doc and rebuild all digests.

If a doc can't be opened (no connector, no access): tell the user which one and ask them to connect Google Drive or Microsoft 365 (claude.ai Settings > Connectors), share the doc with their account, or paste the relevant section. An existing digest may be used meanwhile, but say how old it is. **Never guess a procedure the SOP would define.** Where the SOP and a live event disagree, report the difference and ask.

**Cite your sources.** When steps, rules or text come from an SOP, tag each one with where it came from, e.g. `(SOP: Event setup > Late-fee cutoff)`, and say once per answer whether you used the local digest (with the doc's last-modified date) or read the doc live. Mark anything not in the SOP as such, e.g. `(not in SOP: Track Rabbit default)`. If you can't point to an SOP section for a procedural step, say so instead of presenting it as the SOP.

## Hard rule: READ ONLY by default

Only make GET calls. Never call a POST/PUT/DELETE endpoint (create, clone, publish, cancel, refund, message blast, check-in, credits, licenses, ...) and never run a script that does, unless the user explicitly asks for that specific write in the current conversation. Some exports are POST (`.../roster/excel`): treat those as writes too.

- **Publishing:** new events are created **unpublished** and stay that way until the user says to publish that event. Edits to a live event only go public on re-publish; same rule.
- **Only edit events you created** in this conversation unless the user explicitly names another event to change.
- When a change isn't approved for the API, give the user click-path steps for the Track Rabbit website (from their SOP where it has them).

The user's org file may relax these rules for their organization (`Rules` section); follow it.

## Access

- Token: `TRACKRABBIT_API_KEY` (also how Bitwarden Secrets Manager supplies it: `reports/get_token.py --bws <project-id>` saves it there, then run tools under `bws run --project-id <id> -- ...`; never `bws secret get`, it prints the value), else `~/.config/trackrabbit/token`, else the macOS Keychain item or Windows Credential Manager generic credential `trackrabbit`, or the Linux keyring entry with service `trackrabbit` (`secret-tool lookup service trackrabbit`; default for `linux/get_token.sh`). The user creates it with `reports/get_token.py`, `mac/get_token.sh [--keychain]`, `linux/get_token.sh [--file]`, or `windows/get_token.ps1`, typing their own login. Never ask for their password and never print the token. On Windows run Python as `py` or `python`, not `python3`.
- Header is `x-api-key`. A bad token silently runs anonymous, so the scripts check `GET /api/User/loggedIn` is `true`.
- Organization: `--org`, else `TRACKRABBIT_ORG`, else the single org the login administers. Pass `--org` from the org file.
- API docs: https://www.trackrabbit.com/swagger/index.html (spec `/swagger/v1/swagger.json`). Endpoint map and lessons learned: [references/api.md](references/api.md).

## Tools (all GET-only)

Paths are relative to the repo root.

| Task | Command |
| --- | --- |
| Organizations your login belongs to | `.claude/skills/trackrabbit/scripts/event_config.py orgs` |
| List the org's events with ids | `.claude/skills/trackrabbit/scripts/event_config.py list [--org ID]` |
| See how an event is set up (every wizard step) | `.claude/skills/trackrabbit/scripts/event_config.py show <event-id>` |
| Save raw setup JSON for one/all events | `.claude/skills/trackrabbit/scripts/event_config.py dump <event-id\|all> [--org ID] --out <dir>` |
| Pull events, reports, rosters to CSV + SQLite | `reports/pull.py --start YYYY-MM-DD --end YYYY-MM-DD [--org ID] [--skip-rosters]` |

For one-off questions (e.g. "how many registrations for X"), import `reports/pull.py` (`Api`, `load_token`, `resolve_org`) and GET the endpoint from api.md; `registeredDrivers` is paged (`page`, `pageSize`, `hasMore`) and includes cancelled entries (`isCancelled`).

Roster and registrant data is member PII: keep it under `reports/data/` (gitignored) or a scratch folder, never commit it, and don't paste personal details into chat beyond what the task needs.

## Reviewing an event

1. Read the SOPs (step 1).
2. `event_config.py list` to find the event (and any paired event, e.g. a volunteer sign-up for the same weekend).
3. `event_config.py show` it, and the same event from the previous year for comparison.
4. Report each mismatch against the SOP with the SOP section and the fix (as website click-path steps unless the user approved API edits).

## Dated changes

Many orgs edit events at set dates (late-fee cutoff, closing a group, locking registrations). Take the timeline from the user's SOP. A safe pattern: a read-only check that lists which changes are due as current -> target diffs, then apply only after the user approves that exact diff, re-read to verify, and never publish as part of it.
