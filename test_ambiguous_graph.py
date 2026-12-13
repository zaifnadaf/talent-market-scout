import json
from pathlib import Path

from langgraph.types import Command
from graph.workflow import graph


config = {
    "configurable": {
        "thread_id": "talent-market-ambiguous-001"
    }
}

initial_state = {
    "role": "Engineer",
    "location": "Texas",
    "currency": "USD",
    "retry_count": 0,
    "run_notes": [],
    "errors": []
}

clarification_questions = []
clarification_answers = {}

print("Starting ambiguous hiring request...")

result = graph.invoke(
    initial_state,
    config=config
)

while "__interrupt__" in result:

    print("\nClarification required:")

    for item in result["__interrupt__"]:
        print(item.value)
        clarification_questions.append(item.value)

    role = input("\nEnter specific job role: ")
    location = input("Confirm location: ")

    clarification_answers = {
        "role": role,
        "location": location
    }

    result = graph.invoke(
        Command(resume=clarification_answers),
        config=config
    )


print("\n========== FINAL RESULT ==========")

print("Unique postings:", result.get("unique_postings", 0))

print("\nMarket Brief:")
print(result.get("market_brief", {}))


# Save sample run
sample_dir = Path("samples/engineer_texas")
sample_dir.mkdir(parents=True, exist_ok=True)

market_brief = result.get("market_brief", {})

if hasattr(market_brief, "model_dump"):
    market_brief = market_brief.model_dump()

with open(
    sample_dir / "market_brief.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(market_brief, file, indent=4, ensure_ascii=False)

with open(
    sample_dir / "market_brief.md",
    "w",
    encoding="utf-8"
) as file:
    file.write(result.get("markdown_report", ""))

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

print("\nAmbiguous sample run saved successfully.")
