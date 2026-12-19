# Instructions for AI agents

This repo holds tools for working with an organization's Track Rabbit events.

- **Read `.claude/skills/trackrabbit/SKILL.md` first** and follow it, including step 0 (load the user's org file at `~/.config/trackrabbit/org.md` and ask for their SOP links if it has none) and step 1 (read the SOP documents live before anything procedural).
- **Read-only by default:** only GET requests unless the user explicitly asks for a specific change. Never publish an event unless told to publish that event.
- **The token** comes from `TRACKRABBIT_API_KEY`, `~/.config/trackrabbit/token`, the macOS Keychain, Windows Credential Manager, or the Linux keyring (see SKILL.md). Never print it, and never ask the user for their Track Rabbit password; they run `get_token` themselves.
- **Pulled data** (`reports/data/`) is personal data. Never commit it or paste it beyond what the task needs.
