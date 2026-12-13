from typing import Literal, Optional
from pydantic import BaseModel, Field


class MarketInsight(BaseModel):

    finding: str

    confidence: Literal[
        "High",
        "Medium",
        "Low"
    ]

    postings_count: int = Field(ge=0)

    explanation: str


class MarketRecommendations(BaseModel):

    suggested_job_title: str

    salary_min: Optional[float] = None

    salary_max: Optional[float] = None

    currency: str = "INR"

    top_skills: list[str] = Field(
        default_factory=list
    )


class HiringOutlook(BaseModel):

    outlook: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill"
    ]

    reason: str


class TalentMarketBrief(BaseModel):

    role: str

    location: str

    summary: str

    insights: list[MarketInsight] = Field(
        default_factory=list
    )

    recommendations: MarketRecommendations

    hiring_outlook: HiringOutlook

    run_notes: list[str] = Field(
        default_factory=list
    )
