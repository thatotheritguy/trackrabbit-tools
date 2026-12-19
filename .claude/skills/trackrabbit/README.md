# trackrabbit (Claude Code skill)

Teaches Claude Code the Track Rabbit API and how to work safely in an organization's events: setup reviews, registration counts, rosters, dated changes like late-fee cutoffs, reports. How **your** organization does things comes from your own SOP documents: the first time, Claude asks for their links and saves them in `~/.config/trackrabbit/org.md` (template: [org.example.md](org.example.md)), then reads them live on every task.

Claude loads the skill automatically when you start `claude` from the repo root and ask about your Track Rabbit organization. [SKILL.md](SKILL.md) holds the instructions Claude follows.

## Ground rules

- **Read-only by default.** Claude only looks unless you ask for a specific change. Say exactly what to change and on which event.
- **New events are created unpublished.** Nothing goes public until you say "publish <event>".
- **Claude only edits events it created**, unless you name another event to change. Otherwise it gives you click-path steps for the website.
- **Your SOPs win.** When the SOP and a live event disagree, Claude reports it and asks. If it can't open an SOP, it tells you instead of guessing.
- Your org file can relax these rules for your organization (`Rules` section).

## Example prompts

### First run

- "Set up the skill." Claude walks you through first-time setup: Python, your token (you run one command in your own terminal), your organization, your SOP links (it checks it can open each one), then saves your org file.
- "Here are our SOPs: <link> covers event setup, <link> covers the late-fee cutoff. Save them."

### Look things up

- "List our upcoming events with their dates and IDs."
- "Show me how next month's race event is set up."
- "How many active registrations does our current license event have, by license type?"
- "What changed between last year's spring race and this year's?"

### Review

- "Check next month's race event against our SOP and list anything that doesn't match, with the fix."
- "What do I need to change at the late-fee cutoff for the spring race, and when?"
- "Give me the click-path to suspend registrations and lower the automatic discount for the cutoff."

### Build (needs your explicit go-ahead for API writes)

- "Copy last year's spring race to next year's dates, update the text to our current SOP, and leave it unpublished for me to review."

### Reports

- "Pull this year's events, registrations and transactions into CSV."
- "Back up last weekend's event (rosters, registrants, reports) before we archive it."

Pulled data contains members' personal and payment details. It stays in `reports/data/`, which git ignores. Don't share it.

## Files

| File | What it is |
|---|---|
| [SKILL.md](SKILL.md) | Instructions Claude follows (org file, SOP reading, rules, access, tools) |
| [org.example.md](org.example.md) | Template for your org file (`~/.config/trackrabbit/org.md`): org ID, SOP links, rules |
| [references/api.md](references/api.md) | Track Rabbit API map: safe reads, writes that need approval, cloning and editing lessons |
| [scripts/event_config.py](scripts/event_config.py) | Read-only: `orgs`, `list`, `show <id>`, `dump` an event's setup |
