# .claude/commands/test-agent.md

---
description: Run all tests and a sample agent query
---

Run the full test suite and a sample agent query.

Steps:
1. Run unit tests: `pytest tests/ -v`
2. Check OpenAI API key is set: test `os.getenv("OPENAI_API_KEY")` exists
3. Run a sample query: `python main.py "What is the capital of France?" -v`
4. Confirm:
   - All tests pass
   - Sample query returns a sensible answer
   - No import errors
   - Agent loops terminate properly (no KeyError: '__end__')
5. Report any failures with stack traces
