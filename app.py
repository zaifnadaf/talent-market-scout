
import uuid
import streamlit as st

from langgraph.types import Command
from graph.workflow import graph


# -----------------------------
# Page configuration
# -----------------------------

st.set_page_config(
    page_title="Talent Market Scout",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Talent Market Scout")
st.caption(
    "AI-powered talent market analysis using real job postings."
)


# -----------------------------
# Session state
# -----------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "graph_result" not in st.session_state:
    st.session_state.graph_result = None

if "pending_interrupt" not in st.session_state:
    st.session_state.pending_interrupt = False


# -----------------------------
# Helper functions
# -----------------------------

def get_interrupts(result):
    """Return any pending LangGraph interrupts."""
    return result.get("__interrupt__", [])


def run_graph(initial_state):
    """Start a new graph execution."""
    st.session_state.thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }

    result = graph.invoke(initial_state, config=config)

    st.session_state.graph_result = result
    st.session_state.pending_interrupt = bool(
        get_interrupts(result)
    )


def resume_graph(answers):
    """Resume an interrupted graph execution."""
    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }

    result = graph.invoke(
        Command(resume=answers),
        config=config
    )

    st.session_state.graph_result = result
    st.session_state.pending_interrupt = bool(
        get_interrupts(result)
    )


# -----------------------------
# Hiring request form
# -----------------------------

st.subheader("1. Enter your hiring requirements")

with st.form("hiring_request_form"):

    role = st.text_input(
        "Job Role",
        placeholder="Example: Data Analyst"
    )

    location = st.text_input(
        "Location",
        placeholder="Example: Bangalore, India"
    )

    col1, col2 = st.columns(2)

    with col1:
        seniority = st.selectbox(
            "Seniority",
            ["Not specified", "Fresher", "Junior", "Mid-level", "Senior"]
        )

    with col2:
        work_mode = st.selectbox(
            "Work Mode",
            ["Not specified", "Remote", "Hybrid", "Onsite"]
        )

    currency = st.selectbox(
        "Salary Currency",
        ["INR", "USD", "GBP", "EUR"]
    )

    submitted = st.form_submit_button(
        "🔍 Analyze Talent Market",
        use_container_width=True
    )

    if submitted:

        if not role.strip() or not location.strip():
            st.error("Please enter both a job role and location.")

        else:
            initial_state = {
                "role": role.strip(),
                "location": location.strip(),
                "seniority": (
                    None if seniority == "Not specified"
                    else seniority
                ),
                "work_mode": (
                    None if work_mode == "Not specified"
                    else work_mode
                ),
                "currency": currency,
                "retry_count": 0,
                "run_notes": [],
                "errors": []
            }

            with st.spinner("Analyzing the talent market..."):
                try:
                    run_graph(initial_state)
                except Exception as error:
                    st.error(f"Analysis failed: {error}")


# -----------------------------
# Human-in-the-loop clarification
# -----------------------------

result = st.session_state.graph_result

if result and st.session_state.pending_interrupt:

    st.divider()
    st.subheader("2. Clarification required")

    interrupts = get_interrupts(result)
    interrupt_value = interrupts[0].value if interrupts else {}

    st.info(
        str(interrupt_value)
        if interrupt_value
        else "Please clarify your hiring requirements."
    )

    current_role = result.get("role", "")
    current_location = result.get("location", "")

    with st.form("clarification_form"):

        clarified_role = st.text_input(
            "Confirm or update job role",
            value=current_role
        )

        clarified_location = st.text_input(
            "Confirm or update location",
            value=current_location
        )

        clarification_submitted = st.form_submit_button(
            "Submit Clarification",
            use_container_width=True
        )

        if clarification_submitted:

            if not clarified_role.strip() or not clarified_location.strip():
                st.error("Both role and location are required.")

            else:
                answers = {
                    "role": clarified_role.strip(),
                    "location": clarified_location.strip()
                }

                with st.spinner("Continuing market analysis..."):
                    try:
                        resume_graph(answers)
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not resume analysis: {error}")


# -----------------------------
# Final report
# -----------------------------

result = st.session_state.graph_result

if result and not st.session_state.pending_interrupt:

    market_brief = result.get("market_brief")
    markdown_report = result.get("markdown_report", "")

    if market_brief:

        st.divider()
        st.subheader("3. Talent Market Report")

        # Support both Pydantic objects and dictionaries
        if hasattr(market_brief, "model_dump"):
            market_brief = market_brief.model_dump()

        if isinstance(market_brief, dict):

            st.markdown("### Market Summary")
            st.write(market_brief.get("summary", "No summary available."))

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Job Role",
                    market_brief.get("role", "N/A")
                )

            with col2:
                st.metric(
                    "Location",
                    market_brief.get("location", "N/A")
                )

            st.markdown("### Hiring Outlook")

            outlook = market_brief.get("hiring_outlook", {})

            if hasattr(outlook, "model_dump"):
                outlook = outlook.model_dump()

            if isinstance(outlook, dict):
                st.write(outlook.get("outlook", "N/A"))
                st.write(outlook.get("reason", ""))

        if markdown_report:
            st.divider()
            st.markdown(markdown_report)

            st.download_button(
                label="⬇️ Download Market Report",
                data=markdown_report,
                file_name="talent_market_report.md",
                mime="text/markdown",
                use_container_width=True
            )

    else:
        st.warning("The graph completed without producing a market brief.")


# -----------------------------
# Reset
# -----------------------------

if st.session_state.graph_result:

    if st.button("🔄 Start New Analysis"):
        st.session_state.thread_id = None
        st.session_state.graph_result = None
        st.session_state.pending_interrupt = False
        st.rerun()
