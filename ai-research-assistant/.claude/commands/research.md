# .claude/commands/research.md

---
description: Run a research question through the AI agent
---

Run the research agent on the topic the user provides.

Steps:
1. Ask the user for their research question if not provided as $ARGUMENTS
2. Execute: `python main.py "$ARGUMENTS" -v`
3. Review the agent's reasoning trace
4. Identify any errors, hallucinations, or missing sources
5. Summarize the report quality and suggest improvements to prompts

Report back:
- ✅ What worked well
- ⚠️ Any issues found
- 💡 Suggested prompt or tool improvements