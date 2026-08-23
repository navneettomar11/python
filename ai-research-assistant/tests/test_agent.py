"""Tests for src.agent.ResearchAgent."""

from langchain_core.messages import AIMessage, HumanMessage

from src.agent import SYSTEM_PROMPT, ResearchAgent
from src.tools import ALL_TOOLS


def _make_agent(mocker, llm_responses):
    """Build a ResearchAgent with ChatOpenAI mocked out.

    llm_responses: list of AIMessage objects returned on successive
    llm.invoke() calls (mirrors the ReAct loop's agent -> tools -> agent path).
    """
    mock_llm = mocker.Mock()
    mock_llm.invoke.side_effect = llm_responses

    mock_chat_cls = mocker.patch("src.agent.ChatOpenAI")
    mock_chat_cls.return_value.bind_tools.return_value = mock_llm

    agent = ResearchAgent(model_name="gpt-4", temperature=0.0)
    return agent, mock_chat_cls, mock_llm


# ─────────────────────────────────────
# Initialization
# ─────────────────────────────────────
def test_init_binds_all_tools_to_the_llm(mocker):
    """Regression test: the LLM must be bound to ALL_TOOLS, or the agent can
    never emit tool calls and silently falls back to answering from memory
    instead of actually searching/scraping.
    """
    agent, mock_chat_cls, _ = _make_agent(mocker, [AIMessage(content="done")])

    mock_chat_cls.return_value.bind_tools.assert_called_once_with(ALL_TOOLS)
    assert agent.llm is mock_chat_cls.return_value.bind_tools.return_value


def test_init_passes_model_and_temperature_to_chat_openai(mocker):
    """Test that constructor args are forwarded to ChatOpenAI correctly."""
    mock_chat_cls = mocker.patch("src.agent.ChatOpenAI")
    mock_chat_cls.return_value.bind_tools.return_value = mocker.Mock()

    ResearchAgent(model_name="gpt-4o-mini", temperature=0.3)

    mock_chat_cls.assert_called_once_with(model="gpt-4o-mini", temperature=0.3)


# ─────────────────────────────────────
# _agent_node
# ─────────────────────────────────────
def test_agent_node_prepends_system_prompt_and_returns_response(mocker):
    """Test normal usage: the system prompt is prepended before invoking the LLM."""
    ai_response = AIMessage(content="answer")
    agent, _, mock_llm = _make_agent(mocker, [ai_response])

    state = {"messages": [HumanMessage(content="question")], "iteration_count": 0}
    result = agent._agent_node(state)

    called_messages = mock_llm.invoke.call_args.args[0]
    assert called_messages[0].content == SYSTEM_PROMPT
    assert called_messages[1].content == "question"
    assert result["messages"] == [ai_response]


def test_agent_node_increments_iteration_count(mocker):
    """Test that each agent turn increments iteration_count by one."""
    agent, _, _ = _make_agent(mocker, [AIMessage(content="answer")])

    state = {"messages": [HumanMessage(content="q")], "iteration_count": 4}
    result = agent._agent_node(state)

    assert result["iteration_count"] == 5


def test_agent_node_defaults_iteration_count_to_zero_when_missing(mocker):
    """Test boundary condition: missing iteration_count starts at 0."""
    agent, _, _ = _make_agent(mocker, [AIMessage(content="answer")])

    state = {"messages": [HumanMessage(content="q")]}
    result = agent._agent_node(state)

    assert result["iteration_count"] == 1


# ─────────────────────────────────────
# research() — full graph loop
# ─────────────────────────────────────
def test_research_with_no_tool_calls_returns_llm_answer_directly(mocker):
    """Happy path: LLM answers immediately without needing any tools."""
    final = AIMessage(content="Paris is the capital of France.")
    agent, _, mock_llm = _make_agent(mocker, [final])

    result = agent.research("What is the capital of France?")

    assert result["final_report"] == "Paris is the capital of France."
    assert result["iteration_count"] == 1
    mock_llm.invoke.assert_called_once()


def test_research_executes_tool_calls_before_producing_final_report(mocker):
    """Regression test for the ReAct loop: when the LLM requests a tool call,
    the tools node must actually run the real tool and feed its output back,
    and the loop must terminate once the LLM stops requesting tools.
    """
    tool_call_response = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "word_count",
                "args": {"text": "hello world"},
                "id": "call_1",
            }
        ],
    )
    final_response = AIMessage(content="The text has 2 words.")
    agent, _, mock_llm = _make_agent(mocker, [tool_call_response, final_response])

    result = agent.research("How many words are in 'hello world'?")

    assert result["final_report"] == "The text has 2 words."
    assert result["iteration_count"] == 2
    assert mock_llm.invoke.call_count == 2

    # The real word_count tool should have run and its ToolMessage fed back to the LLM.
    tool_messages = [m for m in result["messages"] if type(m).__name__ == "ToolMessage"]
    assert len(tool_messages) == 1
    assert tool_messages[0].content == "2"


def test_research_seeds_messages_with_the_user_query(mocker):
    """Test that the initial HumanMessage matches the user's query."""
    agent, _, _ = _make_agent(mocker, [AIMessage(content="answer")])

    result = agent.research("my question")

    assert result["messages"][0].content == "my question"
    assert isinstance(result["messages"][0], HumanMessage)
