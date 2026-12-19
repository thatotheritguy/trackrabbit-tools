---
name: trackrabbit
description: Help an organization run Track Rabbit (motorsport event registration) - event setup and review, registration counts and rosters, dated changes like late-fee cutoffs, reports - using read-only API tools and the organization's own SOP documents. Use for any question or task about the user's Track Rabbit organization, its events, registrations, or its Track Rabbit procedures.
---

# Track Rabbit

This skill works for any Track Rabbit organization. It knows the API and has read-only tools. **How your organization does things comes from your own SOP documents**, which the user links in the org file below.

## Step 0: load the org file (every task)

Read `~/.config/trackrabbit/org.md` (on Windows `%USERPROFILE%\.config\trackrabbit\org.md`). It lives outside the repo so it survives updates. Its format is [org.example.md](org.example.md).

- **File missing, or it has no organization:** run `scripts/event_config.py orgs` to list the organizations the user's login belongs to, and ask which one to use. Ask for a short name for it too.
- **No SOP links in the file:** ask the user, once per task, for links to their SOP documents: event setup, late-fee or cutoff procedures, roster/credits/refunds, licensing or membership, anything else about how they use Track Rabbit. Say that online docs the AI can read (Google Docs, a web page, Notion, ...) work best, because the live version is read every time. If they have none, continue without and say so.
- **Offer to save** what they told you to the org file (create it from org.example.md). Only write it when the user agrees.

## Step 1: read the SOPs live

For anything procedural (how to build, review or change an event), read the linked SOP documents **at the start of the task, every time**. Don't rely on memory or an old copy: SOPs change.

- Google Docs/Drive: use the Google Drive or Google Docs connector (Drive `read_file_content` for text).
- Public web pages: fetch them.
- If a document can't be opened (no connector, no access), tell the user which one and ask them to connect Google Drive (claude.ai Settings > Connectors), share the doc with their account, or paste the relevant section. **Never guess a procedure the SOP would define.**
- Where the SOP and a live event disagree, report the difference and ask. Don't pick one silently.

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
