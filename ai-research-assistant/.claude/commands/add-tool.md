# .claude/commands/add-tool.md

---
description: Scaffold a new LangChain tool with best practices
---

Help the user add a new tool/skill to the AI Research Assistant.

The user wants to add a tool that: $ARGUMENTS

Steps:
1. Ask clarifying questions:
   - Which API/service does it use?
   - What inputs does it need?
   - What does it return?
2. Determine the right skill category (search, data, productivity, etc.)
3. Create the file at `src/skills/<name>_skill.py` with:
   - Proper `@tool` decorator
   - Comprehensive docstring (LLM reads this to decide when to use it!)
   - Type hints on all arguments
   - Try/except with graceful error returns
   - Sensible defaults
4. Register it in `src/skills/__init__.py`
5. Verify it imports correctly: `python -c "from src.skills import ALL_SKILLS; print(len(ALL_SKILLS))"`
6. Update README.md's "Tech Stack" section if relevant
7. Run `/test-agent` to confirm nothing broke

Output:
- The complete tool file
- The __init__.py update
- A sample test invocation
