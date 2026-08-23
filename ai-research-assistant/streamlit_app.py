"""Web UI for the research agent."""
import streamlit as st
from src.agent import ResearchAgent

st.set_page_config(page_title="🔍 AI Research Assistant", page_icon="🔍")
st.title("🔍 AI Research Assistant")
st.caption("Ask anything. The agent searches, reads, and writes a report.")

# Cache the agent so it's not reloaded every interaction
@st.cache_resource
def load_agent():
    return ResearchAgent()

agent = load_agent()

question = st.text_input("Your research question:", placeholder="e.g., What is CRISPR?")

if st.button("Research") and question:
    with st.spinner("🤖 Researching... this may take a minute."):
        result = agent.research(question)

    st.success(f"✅ Done in {result['iteration_count']} steps")
    st.markdown(result["final_report"])

    st.download_button(
        "📥 Download Report",
        result["final_report"],
        file_name="report.md",
        mime="text/markdown",
    )
