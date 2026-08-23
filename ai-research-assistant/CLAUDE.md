# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

An autonomous research agent built with LangGraph + LangChain + OpenAI: given a question, it searches the web, scrapes sources, and writes a cited markdown report. Available as a CLI (`main.py`) and a Streamlit UI (`streamlit_app.py`), both driven by the same `ResearchAgent` class in `src/agent.py`.

## Commands

- Activate venv (Windows): `.venv\Scripts\activate` (PowerShell: `.venv\Scripts\Activate.ps1`)
- Install dependencies: `pip install -r requirements.txt`
- Run the CLI: `python main.py "your question"` (omit the question to be prompted interactively)
  - `--output/-o <file>` saves the report to a file
  - `--verbose/-v` prints the full message trace, not just the final report
- Run the web UI: `streamlit run streamlit_app.py`

No test suite or linter is configured yet.

### Known environment gotcha

`langchain-community`'s `DuckDuckGoSearchRun` (used in `src/tools.py`) requires the `ddgs` package at import time, but `requirements.txt` only lists `duckduckgo-search` (an older, differently-named package). If imports fail with `ModuleNotFoundError: No module named 'ddgs'`, run `pip install ddgs`.

## Architecture

Everything routes through **`src/agent.py`**'s `ResearchAgent`, which builds a LangGraph `StateGraph` with two nodes:

- `agent` node (`_agent_node`) — prepends the fixed `SYSTEM_PROMPT`, calls the LLM (`ChatOpenAI`) on the running message list, and increments `iteration_count`.
- `tools` node — a prebuilt `ToolNode` wrapping `ALL_TOOLS` from `src/tools.py`.

`tools_condition` (from `langgraph.prebuilt`) forms the conditional edge out of `agent`: if the LLM's response contains tool calls, control goes to `tools`; otherwise the graph ends. `tools` always routes back to `agent`, giving the ReAct-style loop (reason → act → observe → repeat) until the model responds without further tool calls or `MAX_ITERATIONS` (via `recursion_limit = MAX_ITERATIONS * 2`) is hit.

Graph state (`AgentState`, a `TypedDict`) carries `messages` (accumulated via `add_messages`), `final_report`, and `iteration_count`. `ResearchAgent.research()` seeds `messages` with the user's question and, after `graph.invoke`, sets `final_report` to the last message's content.

**`src/tools.py`** defines the tool set consumed by the `tools` node:
- `search` — `DuckDuckGoSearchRun()`, used directly as a LangChain tool.
- `search_website(url)` — fetches a URL with `requests`, strips `script`/`style`/`nav`/`footer`/`header` via BeautifulSoup, and returns up to 5000 chars of visible text.
- `word_count(text)` — for report length checks.

New tools must be added to `ALL_TOOLS` to be reachable by the agent.

**`src/config.py`** loads `.env` (via `python-dotenv`) and exposes settings as module-level constants (`DEFAULT_MODEL_NAME`, `DEFAULT_TEMPERATURE`, `MAX_ITERATIONS`, `MAX_SERP_RESULTS`, `OPENAI_API_KEY`), each backed by an env var with a default. `.env.example` documents the expected keys (`OPENAI_API_KEY` required; `ANTHROPIC_API_KEY`, `TAVILY_API_KEY` optional/unused by current code).

`main.py` and `streamlit_app.py` are thin entry points — both just instantiate `ResearchAgent` and call `.research(question)`; keep behavior differences between the two UIs minimal and push shared logic into `src/`.
