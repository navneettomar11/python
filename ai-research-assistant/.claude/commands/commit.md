# .claude/commands/commit.md

---
description: Create a well-formatted git commit
---

Create a commit for the current changes with a high-quality message.

Steps:
1. Run `git status` and `git diff --staged` (or `git diff` if nothing staged)
2. Analyze the changes
3. Stage files: `git add <relevant files>` (never commit .env, __pycache__, etc.)
4. Generate a commit message using Conventional Commits:
   - `feat:` new feature
   - `fix:` bug fix
   - `docs:` documentation
   - `refactor:` code change without behavior change
   - `test:` adding tests
   - `chore:` maintenance
5. Format:
