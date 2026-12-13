import re
from collections import Counter
from statistics import mean


SKILL_KEYWORDS = [
    "python",
    "sql",
    "excel",
    "advanced excel",
    "power bi",
    "tableau",
    "machine learning",
    "deep learning",
    "pandas",
    "numpy",
    "statistics",
    "data visualization",
    "aws",
    "azure",
    "tensorflow",
    "pytorch",
    "spark",
    "scikit-learn",
    "communication",
    "data analysis",
]


def contains_skill(description: str, skill: str) -> bool:
    """Check for a skill without matching partial words."""

    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(skill)
        + r"(?![a-z0-9])"
    )

    return bool(re.search(pattern, description))


def analyze_demand(jobs: list[dict]) -> dict:
    """Calculate job demand and company distribution."""

    companies = [
        job.get("company")
        for job in jobs
        if job.get("company")
    ]

    company_counts = Counter(companies)

    return {
        "total_postings": len(jobs),
        "unique_companies": len(set(companies)),
        "top_hiring_companies": [
            {
                "company": company,
                "postings": count,
            }
            for company, count in company_counts.most_common(10)
        ],
    }


def analyze_compensation(jobs: list[dict]) -> dict:
    """
    Analyse only salary records with known currency and period.

    Predicted salaries and records with unknown periods
    are excluded from comparable salary statistics.
    """

    comparable_salaries = []
    excluded_predicted = 0
    excluded_missing_period = 0
    excluded_missing_currency = 0
    excluded_missing_salary = 0

    for job in jobs:

        salary_min = job.get("salary_min")
        salary_max = job.get("salary_max")

        if salary_min is None and salary_max is None:
            excluded_missing_salary += 1
            continue

        predicted = str(
            job.get("salary_is_predicted", "")
        ).strip().lower() in {
            "1", "true", "yes"
        }

        if predicted:
            excluded_predicted += 1
            continue

        currency = job.get("salary_currency")
        period = job.get("salary_period")

        if not currency:
            excluded_missing_currency += 1
            continue

        if not period:
            excluded_missing_period += 1
            continue

        if salary_min is not None and salary_max is not None:
            salary_value = (
                float(salary_min) + float(salary_max)
            ) / 2

        elif salary_min is not None:
            salary_value = float(salary_min)

        else:
            salary_value = float(salary_max)

        comparable_salaries.append({
            "value": salary_value,
            "currency": currency,
            "period": period,
        })

    # Do not combine different currencies or pay periods.
    groups = {}

    for salary in comparable_salaries:

        key = (
            salary["currency"],
            salary["period"],
        )

        groups.setdefault(key, []).append(
            salary["value"]
        )

    salary_groups = []

    for (currency, period), values in groups.items():

        salary_groups.append({
            "currency": currency,
            "period": period,
            "sample_count": len(values),
            "average": round(mean(values), 2),
            "minimum": round(min(values), 2),
            "maximum": round(max(values), 2),
        })

    return {
        "jobs_with_salary": (
            len(jobs) - excluded_missing_salary
        ),
        "comparable_salary_records": len(
            comparable_salaries
        ),
        "salary_groups": salary_groups,
        "excluded_predicted": excluded_predicted,
        "excluded_missing_period": excluded_missing_period,
        "excluded_missing_currency": excluded_missing_currency,
        "excluded_missing_salary": excluded_missing_salary,
        "note": (
            "Salary statistics include only non-predicted "
            "records with known currency and pay period. "
            "Different currencies and periods are not combined."
        ),
    }


def analyze_skills(jobs: list[dict]) -> dict:
    """Count the number of postings mentioning each skill."""

    skill_counts = Counter()

    for job in jobs:

        description = (
            job.get("description") or ""
        ).lower()

        title = (
            job.get("title") or ""
        ).lower()

        searchable_text = f"{title} {description}"

        for skill in SKILL_KEYWORDS:

            if contains_skill(searchable_text, skill):
                skill_counts[skill] += 1

    total_jobs = len(jobs)

    skills = []

    for skill, count in skill_counts.most_common():

        percentage = (
            round((count / total_jobs) * 100, 2)
            if total_jobs else 0
        )

        skills.append({
            "skill": skill,
            "postings_count": count,
            "percentage": percentage,
        })

    return {
        "total_postings": total_jobs,
        "skills": skills,
    }


def analyze_market_data(jobs: list[dict]) -> dict:
    """Run all deterministic market analysis functions."""

    return {
        "demand_analysis": analyze_demand(jobs),
        "compensation_analysis": analyze_compensation(jobs),
        "skills_analysis": analyze_skills(jobs),
    }
