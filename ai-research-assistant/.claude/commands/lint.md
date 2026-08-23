# .claude/commands/lint.md

---
description: Lint, format, and type-check the Python codebase
---

Run code quality checks across the project.

Steps:
1. Format with Black: `black src/ main.py tests/`
2. Sort imports: `isort src/ main.py tests/`
3. Lint with Ruff/Flake8: `ruff check src/ main.py tests/`
4. Type check with mypy: `mypy src/`
5. Auto-fix what's safe
6. Report remaining issues

If tools aren't installed:
