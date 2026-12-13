# Talent Market Scout Agent

An AI-powered talent market research agent that analyzes real job postings to identify hiring demand, compensation trends, and frequently requested skills for a specified role and location.

## Project Overview

The Talent Market Scout Agent uses Python, LangGraph, Gemini, and the Adzuna Jobs API to collect and analyze job market data.

It supports hiring request clarification, job search planning, job-posting collection, deduplication, market analysis, and structured report generation.

## Features

- **Hiring Request Intake:** Accepts job role, location, seniority, work mode, and currency.
- **Human-in-the-Loop Clarification:** Requests clarification for vague hiring requests and resumes execution using LangGraph interrupts.
- **Search Planning:** Generates relevant job-title variations and search queries.
- **Job Search:** Retrieves real job postings using the Adzuna API.
- **Deduplication:** Removes duplicate job postings.
- **Market Analysis:** Analyzes hiring demand, compensation information, and frequently requested skills.
- **Structured Output:** Generates a Pydantic-validated JSON market brief and a Markdown report.
- **Retry Handling:** Broadens the search when the collected postings are insufficient, with a maximum of two retries.

## Technology Stack

- Python
- LangGraph
- LangChain
- Google Gemini
- Adzuna Jobs API
- Pydantic
- Streamlit

## Project Structure

```text
talent-market-scout/
├── app.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── config/
│   └── settings.py
│
├── graph/
│   ├── state.py
│   ├── workflow.py
│   └── nodes.py
│
├── tools/
│   └── job_search.py
│
├── services/
│   ├── adzuna.py
│   ├── deduplication.py
│   └── market_analysis.py
│
├── schemas/
│   └── market_brief.py
│
├── prompts/
│   └── analysis_prompt.py
│
├── samples/
│   ├── data_analyst_bangalore/
│   └── engineer_texas/
│
└── outputs/
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd talent-market-scout
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your API credentials:

```env
GOOGLE_API_KEY=your_gemini_api_key
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
ADZUNA_COUNTRY=in
```

Do not commit your `.env` file or expose API credentials.

## Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Enter the hiring request and submit it to generate the talent market brief.

## Running Sample Tests

Data Analyst – Bangalore:

```bash
python test_graph.py
```

Ambiguous Engineer Request – Texas:

```bash
python test_ambiguous_graph.py
```

The second test demonstrates human-in-the-loop clarification. When prompted, specify the role as Software Engineer and confirm Texas as the location.

## Sample Outputs

The `samples/` directory contains two sample runs:

1. **Data Analyst – Bangalore:** Demonstrates a clear hiring request and market analysis.
2. **Software Engineer – Texas:** Demonstrates clarification of an ambiguous hiring request and resumed execution.

Each sample contains a JSON market brief, Markdown report, and clarification record.

## Environment and API Requirements

The application requires valid Google Gemini and Adzuna API credentials. API availability and free-tier usage limits depend on the respective providers.

## Author

Developed as part of the Joveo AI Enablement Intern technical assessment.