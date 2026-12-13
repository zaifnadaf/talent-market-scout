
from typing import TypedDict, Optional, Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from operator import add


class TalentMarketState(TypedDict, total=False):

    # Hiring requirements
    role: str
    location: str
    seniority: Optional[str]
    employment_type: Optional[str]
    work_mode: Optional[str]
    currency: str

    # Request validation and clarification
    is_request_clear: bool
    clarification_questions: list[str]
    clarification_answers: dict

    # Search planning
    search_titles: list[str]
    search_location: str
    search_queries: list[str]

    # Job postings
    job_postings: list[dict]
    total_postings: int
    unique_postings: int
    retry_count: int
    enough_postings: bool

    # Conversation messages
    messages: Annotated[list[AnyMessage], add_messages]

    # Market analysis
    demand_analysis: dict
    compensation_analysis: dict
    skills_analysis: dict

    # Final report
    market_brief: dict
    markdown_report: str

    # Logs
    errors: Annotated[list[str], add]
    run_notes: Annotated[list[str], add]
