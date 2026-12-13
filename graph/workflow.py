from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import ToolNode, tools_condition

from graph.state import TalentMarketState

from graph.nodes import (
    validate_request,
    clarify_request,
    plan_search,
    gemini_agent,
    collect_tool_results,
    check_postings,
    broaden_search,
    analyze_market,
    generate_brief,
)

from tools.job_search import search_job_postings


# --------------------------------------------------
# REQUEST ROUTING
# --------------------------------------------------

def route_request(state: TalentMarketState):

    if state.get("is_request_clear", False):
        return "plan_search"

    return "clarify_request"


# --------------------------------------------------
# POSTING ROUTING
# --------------------------------------------------

def route_postings(state: TalentMarketState):

    if state.get("enough_postings", False):
        return "analyze_market"

    if state.get("retry_count", 0) < 2:
        return "broaden_search"

    return "analyze_market"


# --------------------------------------------------
# BUILD GRAPH
# --------------------------------------------------

def build_graph():

    builder = StateGraph(TalentMarketState)

    # Register nodes
    builder.add_node(
        "validate_request",
        validate_request
    )

    builder.add_node(
        "clarify_request",
        clarify_request
    )

    builder.add_node(
        "plan_search",
        plan_search
    )

    builder.add_node(
        "gemini_agent",
        gemini_agent
    )

    builder.add_node(
        "tools",
        ToolNode([search_job_postings])
    )

    builder.add_node(
        "collect_tool_results",
        collect_tool_results
    )

    builder.add_node(
        "check_postings",
        check_postings
    )

    builder.add_node(
        "broaden_search",
        broaden_search
    )

    builder.add_node(
        "analyze_market",
        analyze_market
    )

    builder.add_node(
        "generate_brief",
        generate_brief
    )

    # Starting point
    builder.add_edge(
        START,
        "validate_request"
    )

    # Request validation
    builder.add_conditional_edges(
        "validate_request",
        route_request,
        {
            "clarify_request": "clarify_request",
            "plan_search": "plan_search"
        }
    )

    # Revalidate after human clarification
    builder.add_edge(
        "clarify_request",
        "validate_request"
    )

    # Search planning
    builder.add_edge(
        "plan_search",
        "gemini_agent"
    )

    # Gemini decides whether to call the tool
    builder.add_conditional_edges(
        "gemini_agent",
        tools_condition,
        {
            "tools": "tools",
            END: "collect_tool_results"
        }
    )

    # Execute tool and return result to Gemini
    builder.add_edge(
        "tools",
        "gemini_agent"
    )

    # Collect results after Gemini finishes
    builder.add_edge(
        "collect_tool_results",
        "check_postings"
    )

    # Check whether enough postings were collected
    builder.add_conditional_edges(
        "check_postings",
        route_postings,
        {
            "analyze_market": "analyze_market",
            "broaden_search": "broaden_search"
        }
    )

    # Retry with broadened search
    builder.add_edge(
        "broaden_search",
        "gemini_agent"
    )

    # Analysis and final report
    builder.add_edge(
        "analyze_market",
        "generate_brief"
    )

    builder.add_edge(
        "generate_brief",
        END
    )

    # Checkpointing
    checkpointer = InMemorySaver()

    return builder.compile(
        checkpointer=checkpointer
    )


graph = build_graph()
