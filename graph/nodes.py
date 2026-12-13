import json
import re
from collections import Counter
from statistics import mean

from langgraph.types import interrupt
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES

from config.settings import GOOGLE_API_KEY, GEMINI_MODEL
from tools.job_search import search_job_postings
from schemas.market_brief import TalentMarketBrief
from services.deduplication import deduplicate_jobs

from services.market_analysis import analyze_market_data


# --------------------------------------------------
# GEMINI MODEL
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GOOGLE_API_KEY
)

llm_with_tools = llm.bind_tools([search_job_postings])


# --------------------------------------------------
# REQUEST VALIDATION
# --------------------------------------------------

def validate_request(state):

    role = (state.get("role") or "").strip()
    location = (state.get("location") or "").strip()

    questions = []

    if not role:
        questions.append(
            "Which job role are you hiring for?"
        )

    elif role.lower() in {
        "engineer",
        "developer",
        "analyst"
    }:
        questions.append(
            f"Could you specify the type of {role}? "
            "For example, Software Engineer or Data Analyst."
        )

    if not location:
        questions.append(
            "Which city or region should we search?"
        )

    return {
        "is_request_clear": len(questions) == 0,
        "clarification_questions": questions,
        "run_notes": ["Hiring request validated."]
    }


# --------------------------------------------------
# HUMAN-IN-THE-LOOP CLARIFICATION
# --------------------------------------------------

def clarify_request(state):

    questions = state.get(
        "clarification_questions", []
    )

    answers = interrupt({
        "message": "Please clarify your hiring request.",
        "questions": questions,
        "current_role": state.get("role", ""),
        "current_location": state.get("location", "")
    })

    if not isinstance(answers, dict):
        answers = {}

    updated_role = (
        answers.get("role") or state.get("role", "")
    )

    updated_location = (
        answers.get("location")
        or state.get("location", "")
    )

    return {
        "role": updated_role,
        "location": updated_location,
        "clarification_answers": answers,
        "run_notes": ["User clarification received."]
    }


# --------------------------------------------------
# SEARCH PLANNING
# --------------------------------------------------

def plan_search(state):

    role = state["role"]
    location = state["location"]

    titles = [role]

    if role.lower() == "data analyst":
        titles.extend([
            "Business Data Analyst",
            "Reporting Analyst",
            "BI Analyst"
        ])

    elif role.lower() == "software engineer":
        titles.extend([
            "Software Developer",
            "Python Developer",
            "Backend Engineer"
        ])

    elif role.lower() == "machine learning engineer":
        titles.extend([
            "ML Engineer",
            "AI Engineer",
            "Machine Learning Developer"
        ])

    titles = list(dict.fromkeys(titles))

    return {
        "search_titles": titles,
        "search_location": location,
        "search_queries": [
            f"{title} {location}"
            for title in titles
        ],
        "retry_count": 0,
        "job_postings": [],
        "total_postings": 0,
        "unique_postings": 0,
        "run_notes": ["Search plan generated."]
    }


# --------------------------------------------------
# GEMINI AGENT
# --------------------------------------------------

def gemini_agent(state):

    role = state["role"]
    location = state["search_location"]

    titles = state.get("search_titles", [])
    retry_count = state.get("retry_count", 0)

    if retry_count == 0:
        selected_role = role
    else:
        selected_role = (
            titles[-1] if titles else role
        )

    system_prompt = f"""
You are a talent market research assistant.

Hiring role: {role}
Location: {location}

Available title variants: {titles}

Current search attempt: {retry_count + 1}

Selected search title: {selected_role}

Instructions:

1. If no search result has been returned yet,
   call search_job_postings exactly once.
2. Use the selected role and location.
3. After receiving the tool result, do NOT call
   the search tool again during this attempt.
4. Summarize the number of jobs returned.
5. Never invent job postings, companies or salaries.
"""

    previous_messages = state.get("messages", [])

    # First invocation
    if not previous_messages:

        human_message = HumanMessage(
            content=(
                f"Search for {selected_role} jobs "
                f"in {location} using the available tool."
            )
        )

        messages = [
            SystemMessage(content=system_prompt),
            human_message
        ]

    else:

        # Continue the previous conversation.
        messages = [
            SystemMessage(content=system_prompt)
        ] + previous_messages

    print("\nDEBUG: Calling Gemini...")
    print("DEBUG: Previous messages:", len(previous_messages))

    response = llm_with_tools.invoke(messages)

    print("DEBUG: Gemini response received.")
    print("DEBUG: Tool calls:", response.tool_calls)

    # IMPORTANT:
    # Save the original HumanMessage in graph state.
    # Save both the user message and Gemini's tool-call response.
    if not previous_messages:
        return {
            "messages": [human_message, response]
        }

    return {
        "messages": [response],
        "run_notes": [
            f"Gemini search agent executed attempt {retry_count + 1}."
        ]
    }

# --------------------------------------------------
# COLLECT TOOL RESULTS
# --------------------------------------------------

def collect_tool_results(state):

    messages = state.get("messages", [])

    new_jobs = []
    total_count = 0

    for message in messages:

        if getattr(message, "type", "") != "tool":
            continue

        content = message.content

        if isinstance(content, list):
            content = "".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
            )

        try:
            result = (
                json.loads(content)
                if isinstance(content, str)
                else content
            )

            if isinstance(result, dict):

                new_jobs.extend(
                    result.get("jobs", [])
                )

                total_count = max(
                    total_count,
                    result.get("total_count", 0)
                )

        except (ValueError, TypeError):
            continue

    existing_jobs = state.get("job_postings", [])

    combined_jobs = deduplicate_jobs(
        existing_jobs + new_jobs
    )

    return {
        "job_postings": combined_jobs,
        "total_postings": max(
            state.get("total_postings", 0),
            total_count
        ),
        "unique_postings": len(combined_jobs),
        "run_notes": [
            f"Collected {len(new_jobs)} postings "
            f"from the latest tool execution.",
            f"Total unique postings: {len(combined_jobs)}."
        ]
    }


# --------------------------------------------------
# CHECK POSTING COUNT
# --------------------------------------------------

def check_postings(state):

    minimum_postings = 20

    unique_count = state.get(
        "unique_postings", 0
    )

    return {
        "enough_postings": (
            unique_count >= minimum_postings
        )
    }


# --------------------------------------------------
# BROADEN SEARCH
# --------------------------------------------------


def broaden_search(state):
    retry = state.get("retry_count", 0) + 1
    role = state.get("role", "").lower()

    if "software" in role or "engineer" in role:
        if retry == 1:
            new_titles = [
                "Application Developer",
                "Backend Software Engineer"
            ]
        else:
            new_titles = [
                "Full Stack Developer",
                "Systems Engineer"
            ]

    elif "data analyst" in role:
        if retry == 1:
            new_titles = [
                "Business Analyst",
                "Business Intelligence Analyst"
            ]
        else:
            new_titles = [
                "Reporting Analyst",
                "Data Reporting Analyst"
            ]

    elif "machine learning" in role or role == "ml engineer":
        if retry == 1:
            new_titles = [
                "AI Engineer",
                "Machine Learning Developer"
            ]
        else:
            new_titles = [
                "Applied ML Engineer",
                "Deep Learning Engineer"
            ]

    else:
        new_titles = [
            f"{state.get('role')} Specialist"
        ]

    titles = list(state.get("search_titles", []))
    titles.extend(new_titles)
    titles = list(dict.fromkeys(titles))

    return {
        "search_titles": titles,
        "retry_count": retry,
        "messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES)],
        "run_notes": [f"Search broadened. Retry {retry} of 2."]
    }


# --------------------------------------------------
# MARKET ANALYSIS
# --------------------------------------------------

def analyze_market(state):

    jobs = state.get("job_postings", [])

    analysis = analyze_market_data(jobs)

    return {
        "demand_analysis": analysis["demand_analysis"],
        "compensation_analysis": analysis["compensation_analysis"],
        "skills_analysis": analysis["skills_analysis"],
        "run_notes": [
            f"Analysed {len(jobs)} unique job postings.",
            "Demand analysis completed.",
            "Compensation analysis completed.",
            "Skills analysis completed."
        ]
    }

# --------------------------------------------------
# GENERATE STRUCTURED MARKET BRIEF
# --------------------------------------------------

def generate_brief(state):

    structured_llm = llm.with_structured_output(
        TalentMarketBrief
    )

    demand = state.get("demand_analysis", {})
    compensation = state.get("compensation_analysis", {})
    skills = state.get("skills_analysis", {})

    analysis_data = {
        "role": state.get("role"),
        "location": state.get("location"),
        "demand": demand,
        "compensation": compensation,
        "skills": skills,
        "postings_analyzed": state.get("unique_postings", 0),
        "retry_count": state.get("retry_count", 0)
    }

    prompt = f"""
You are a talent market research analyst.

Create a structured talent market brief using only
the research data provided below.

RESEARCH DATA:

{json.dumps(analysis_data, indent=2)}

STRICT RULES:

1. Never invent job postings, companies, salaries,
   skill counts or percentages.

2. Use the exact sample counts from the supplied data.

3. Never combine different currencies or salary periods.

4. Do not estimate missing salary information.

5. If comparable salary information is unavailable,
   clearly state that limitation.

6. Use the skills analysis to identify frequently
   requested skills.

7. Assign confidence based on available evidence.

8. Do not claim that this sample represents the
   entire job market.

9. Provide practical hiring recommendations.
"""

    result = structured_llm.invoke(prompt)

    # Calculate top skills from actual analysis.
    top_skills = [
        item["skill"]
        for item in skills.get("skills", [])[:10]
    ]

    # Only recommend salary when sufficient comparable
    # records exist in one currency and pay period.
    salary_min = None
    salary_max = None
    currency = state.get("currency", "INR")

    salary_groups = compensation.get(
        "salary_groups", []
    )

    if len(salary_groups) == 1:

        group = salary_groups[0]

        if group.get("sample_count", 0) >= 3:

            salary_min = group["minimum"]
            salary_max = group["maximum"]
            currency = group["currency"]

    # Override Gemini's unsupported numerical values
    # using the deterministic analysis results.
    updated_recommendations = (
        result.recommendations.model_copy(
            update={
                "salary_min": salary_min,
                "salary_max": salary_max,
                "currency": currency,
                "top_skills": top_skills
            }
        )
    )

    # Use actual execution notes in the JSON report.
    actual_run_notes = state.get("run_notes", []) + [
        "Pydantic-validated market brief generated.",
        "Markdown report generated."
    ]

    result = result.model_copy(
        update={
            "recommendations": updated_recommendations,
            "run_notes": actual_run_notes
        }
    )

    brief = result.model_dump()

    # --------------------------------------------------
    # MARKDOWN REPORT
    # --------------------------------------------------

    markdown = f"""# Talent Market Brief

**Role:** {result.role}

**Location:** {result.location}

## Summary

{result.summary}

## Demand Analysis

- Total postings analysed: {demand.get("total_postings", 0)}
- Unique companies: {demand.get("unique_companies", 0)}

## Market Insights

"""

    for insight in result.insights:

        markdown += (
            f"\n### {insight.finding}\n"
            f"- Confidence: {insight.confidence}\n"
            f"- Sample size: {insight.postings_count}\n"
            f"- Explanation: {insight.explanation}\n"
        )

    markdown += "\n## Compensation Analysis\n"

    if salary_groups:

        for group in salary_groups:

            markdown += (
                f"\n- Currency: {group['currency']}\n"
                f"- Pay period: {group['period']}\n"
                f"- Comparable records: {group['sample_count']}\n"
                f"- Average: {group['average']}\n"
                f"- Minimum: {group['minimum']}\n"
                f"- Maximum: {group['maximum']}\n"
            )

    else:

        markdown += (
            "\nNo comparable salary range could be calculated. "
            "Currency and pay-period information was insufficient.\n"
        )

    markdown += (
        f"\n- Excluded predicted salaries: "
        f"{compensation.get('excluded_predicted', 0)}\n"
        f"- Excluded unknown pay periods: "
        f"{compensation.get('excluded_missing_period', 0)}\n"
        f"- Excluded unknown currencies: "
        f"{compensation.get('excluded_missing_currency', 0)}\n"
    )

    markdown += "\n## Skills Analysis\n"

    for item in skills.get("skills", [])[:10]:

        markdown += (
            f"\n- {item['skill']}: "
            f"{item['postings_count']} postings "
            f"({item['percentage']}%)"
        )

    markdown += "\n\n## Recommendations\n"

    markdown += (
        f"\n- Suggested job title: "
        f"{result.recommendations.suggested_job_title}\n"
    )

    markdown += (
        f"- Top skills: "
        f"{', '.join(top_skills) if top_skills else 'Insufficient data'}\n"
    )

    if salary_min is not None:

        markdown += (
            f"- Comparable salary range: "
            f"{currency} {salary_min:,.0f}–{salary_max:,.0f}\n"
        )

    else:

        markdown += (
            "- Salary recommendation: Not available "
            "from comparable salary records.\n"
        )

    markdown += "\n## Hiring Outlook\n"

    markdown += (
        f"\n**{result.hiring_outlook.outlook}**\n\n"
        f"{result.hiring_outlook.reason}\n"
    )

    markdown += "\n## Run Notes\n"

    for note in actual_run_notes:
        markdown += f"\n- {note}"

    markdown += "\n"

    return {
        "market_brief": brief,
        "markdown_report": markdown,
        "run_notes": [
            "Pydantic-validated market brief generated.",
            "Markdown report generated."
        ]
    }
