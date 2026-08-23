"""Command-line interface for the research agent."""

import argparse
import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).parent))

from src.agent import ResearchAgent


def main():
    parser = argparse.ArgumentParser(
        description=" AI Research Assistant — research any topic using AI"
    )
    parser.add_argument("question", nargs="?", help="Your research question")
    parser.add_argument("--output", "-o", help="Save report to file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show agent steps")
    args = parser.parse_args()

    if not args.question:
        question = input("\n🔍 What would you like to research? > ").strip()
    else:
        question = args.question

    if not question:
        print("❌ Please provide a question.")
        sys.exit(1)

    print(f"\n🤖 Researching: {question}\n")
    print("=" * 70)
    agent = ResearchAgent()
    result = agent.research(question)
    if args.verbose:
        print("\n📋 Agent Trace:\n")
        for i, msg in enumerate(result["messages"]):
            print(f"--- Step {i + 1} ({type(msg).__name__}) ---")
            print(msg.content[:300] + ("..." if len(msg.content) > 300 else ""))
            print()

    report = result["final_report"]
    print("\n" + "=" * 70)
    print("\n📄 Final Report:\n")
    print(report)

    if args.output:
        Path(args.output).write_text(report)
        print(f"\n💾 Saved to {args.output}")

    print(f"\n✅ Done in {result['iteration_count']} steps")


if __name__ == "__main__":
    main()
