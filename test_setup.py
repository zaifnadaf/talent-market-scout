from graph.state import TalentMarketState
from schemas.market_brief import (
    TalentMarketBrief,
    MarketInsight,
    MarketRecommendations,
    HiringOutlook
)

# Test graph state
state: TalentMarketState = {
    "role": "Data Analyst",
    "location": "Bangalore",
    "currency": "INR",
    "retry_count": 0
}

print("Graph state:", state)

# Test Pydantic output
brief = TalentMarketBrief(
    role="Data Analyst",
    location="Bangalore",
    summary="Demand for Data Analysts is being evaluated.",
    insights=[
        MarketInsight(
            finding="SQL is an important skill.",
            confidence="Medium",
            postings_count=10,
            explanation="Found in multiple sample postings."
        )
    ],
    recommendations=MarketRecommendations(
        suggested_job_title="Data Analyst",
        salary_min=400000,
        salary_max=700000,
        currency="INR",
        top_skills=["SQL", "Python", "Power BI"]
    ),
    hiring_outlook=HiringOutlook(
        classification="Competitive",
        reason="Sample assessment data."
    ),
    run_notes=["Architecture test"]
)

print("\nPydantic validation successful!")
print(brief.model_dump_json(indent=4))
