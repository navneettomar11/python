# .claude/commands/review-agent.md

---
description: Debug and review a research agent run
---

The user ran a research query and got unexpected results.

Topic researched: $ARGUMENTS

Steps:
1. Re-run with verbose mode: `python main.py "$ARGUMENTS" -v -o /tmp/agent_review.md`
2. Analyze the agent's reasoning trace:
   - Did it call the right tools?
   - Did it loop unnecessarily?
   - Did it hallucinate URLs or facts?
3. Check the system prompt in `src/agent.py`:
   - Is it clear about when to use each tool?
   - Does it emphasize source citation?
4. Suggest 2-3 prompt improvements
5. Optionally update the SYSTEM_PROMPT if changes are clearly beneficial
