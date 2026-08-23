"""ReAct research agent built with LangGraph."""

from typing import Annotated, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from .config import DEFAULT_MODEL_NAME, DEFAULT_TEMPERATURE, MAX_ITERATIONS
from .tools import ALL_TOOLS


class AgentState(TypedDict):
    """Shared state across all nodes."""

    messages: Annotated[list, add_messages]
    final_report: str
    iteration_count: int


SYSTEM_PROMPT = """You are an expert research assistant.

Your job is to help users by:
1. Breaking down their question into research questions
2. Searching the web for up-to-date information
3. Scraping key sources to read them in detail
4. Synthesizing findings into a clear, well-structured report

Guidelines:
- Always cite your sources with URLs
- Be thorough but concise
- If information conflicts between sources, mention it
- End with a "## Sources" section listing all URLs used
"""


class ResearchAgent:
    """A ReAct research agent that uses LangGraph to perform research tasks."""

    def __init__(
        self,
        model_name: str = DEFAULT_MODEL_NAME,
        temperature: float = DEFAULT_TEMPERATURE,
    ):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature).bind_tools(
            ALL_TOOLS
        )
        self.graph = self._build_graph()
        # Initialize LangGraph and other components here

    def _build_graph(self) -> CompiledStateGraph:
        """Builds the state graph for the research agent."""
        graph = StateGraph(AgentState)

        # Define nodes and transitions here
        graph.add_node("agent", self._agent_node)
        graph.add_node("tools", ToolNode(ALL_TOOLS))

        # Define edges and conditions for transitions between nodes
        graph.add_edge(START, "agent")
        graph.add_conditional_edges("agent", tools_condition)
        graph.add_edge("tools", "agent")

        return graph.compile()

    def _agent_node(self, state: AgentState) -> dict:
        """Defines the behavior of the agent at each node in the graph."""
        # Implement the logic for each node based on the current state
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = self.llm.invoke(messages)
        return {
            "messages": [response],
            "iteration_count": state.get("iteration_count", 0) + 1,
        }

    def research(self, user_query: str) -> str:
        """Run the agent on a research question."""
        initial_state = {
            "messages": [HumanMessage(content=user_query)],
            "final_report": "",
            "iteration_count": 0,
        }
        config = {"recursion_limit": MAX_ITERATIONS * 2}
        result = self.graph.invoke(initial_state, config=config)
        result["final_report"] = result["messages"][-1].content
        return result
