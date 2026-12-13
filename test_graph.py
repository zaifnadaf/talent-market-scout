
import json
from pathlib import Path

from langgraph.types import Command
from graph.workflow import graph


# Use the same thread ID when resuming an interrupted run.
config = {
    "configurable": {
        "thread_id": "talent-market-test-001"
    }
}

initial_state = {
    "role": "Data Analyst",
    "location": "Bangalore",
    "currency": "INR",
    "retry_count": 0,
    "run_notes": [],
    "errors": []
}

# Store clarification questions and answers.
clarification_questions = []
clarification_answers = {}

print("Starting Talent Market Scout Agent...")

result = graph.invoke(
    initial_state,
    config=config
)

# Handle human clarification if requested.
while "__interrupt__" in result:

    print("\nClarification required:")

    for item in result["__interrupt__"]:
        print(item.value)
        clarification_questions.append(item.value)

    role = input("\nEnter job role: ")
    location = input("Enter location: ")

    clarification_answers = {
        "role": role,
        "location": location
    }

    result = graph.invoke(
        Command(
            resume=clarification_answers
        ),
        config=config
    )


# Display final result.
print("\n========== FINAL RESULT ==========")

print("\nUnique postings:")
print(result.get("unique_postings", 0))

print("\nMarket Brief:")
print(result.get("market_brief", {}))

print("\nMarkdown Report:")
print(result.get("markdown_report", ""))


# Create sample output directory.
sample_dir = Path("samples/data_analyst_bangalore")
sample_dir.mkdir(parents=True, exist_ok=True)


# Convert Pydantic model to dictionary.
market_brief = result.get("market_brief", {})

if hasattr(market_brief, "model_dump"):
    market_brief = market_brief.model_dump()


# Save JSON market brief.
with open(
    sample_dir / "market_brief.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        market_brief,
        file,
        indent=4,
        ensure_ascii=False
    )


# Save Markdown market brief.
with open(
    sample_dir / "market_brief.md",
    "w",
    encoding="utf-8"
) as file:
    file.write(
        result.get("markdown_report", "")
    )


# Save clarification questions and answers.
clarification_data = {
    "questions": clarification_questions,
    "answers": clarification_answers
}

with open(
    sample_dir / "clarifications.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        clarification_data,
        file,
        indent=4,
        ensure_ascii=False
    )


print("\nSample run saved successfully.")
print(f"Location: {sample_dir}")
