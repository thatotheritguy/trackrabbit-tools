# Quick start

**1. Get it**

```sh
git clone https://github.com/thatotheritguy/trackrabbit-tools.git
```

or download the [ZIP](https://github.com/thatotheritguy/trackrabbit-tools/archive/refs/heads/main.zip) and unzip it.

**2. Open it in Claude Code**

```sh
cd trackrabbit-tools && claude      # ZIP: cd trackrabbit-tools-main && claude
```

(Windows PowerShell: use `;` instead of `&&`.)

**3. Say "set up this skill"**

Claude walks you through the rest: Python, your Track Rabbit token (one command you run in your own terminal, so your password never goes in the chat), your organization, and links to your SOP docs. Then try "list our upcoming events".

---

You need a Track Rabbit admin login, a Track Rabbit plan that includes API access (check with your Track Rabbit account representative, who can also answer questions about the API), and [Claude Code](https://claude.com/claude-code) (Windows: `irm https://claude.ai/install.ps1 | iex`, macOS/Linux: `curl -fsSL https://claude.ai/install.sh | bash`). If your SOPs are in Google Docs or SharePoint/OneDrive, connect Google Drive or Microsoft 365 at claude.ai **Settings > Connectors** first.

Tested on Windows 11 and Linux; macOS not tested yet. Prefer doing it by hand? [Windows](windows/GETTING_STARTED.md), [Mac](mac/GETTING_STARTED.md), [Linux](linux/GETTING_STARTED.md) guides.
