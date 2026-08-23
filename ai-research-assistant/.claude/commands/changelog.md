# .claude/commands/changelog.md

---
description: Generate a CHANGELOG.md entry from recent git commits
---

Generate a new CHANGELOG.md entry from recent commits.

Steps:
1. Run: `git log --oneline --since="2 weeks ago"` (or appropriate range)
2. Run: `git diff HEAD~10 --stat` to see what changed
3. Categorize commits:
   - ✨ Features
   - 🐛 Bug Fixes
   - 🛠️ Refactors / Chores
   - 📚 Docs
4. Add entry to top of CHANGELOG.md with today's date
5. Follow [Keep a Changelog](https://keepachangelog.com/) format
