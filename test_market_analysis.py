
from services.market_analysis import analyze_market_data


sample_jobs = [
    {
        "title": "Data Analyst",
        "company": "Company A",
        "description": "Python SQL Excel Power BI",
        "salary_min": 800000,
        "salary_max": 1000000,
        "salary_currency": "INR",
        "salary_period": None,
        "salary_is_predicted": "0",
    },
    {
        "title": "Business Analyst",
        "company": "Company B",
        "description": "SQL Python Tableau",
        "salary_min": 900000,
        "salary_max": 1200000,
        "salary_currency": "INR",
        "salary_period": None,
        "salary_is_predicted": "0",
    },
    {
        "title": "Data Analyst",
        "company": "Company C",
        "description": "Excel SQL Statistics",
        "salary_min": None,
        "salary_max": None,
        "salary_currency": None,
        "salary_period": None,
        "salary_is_predicted": "0",
    },
]


result = analyze_market_data(sample_jobs)

print("\n========== DEMAND ANALYSIS ==========")
print(result["demand_analysis"])

print("\n========== COMPENSATION ANALYSIS ==========")
print(result["compensation_analysis"])

print("\n========== SKILLS ANALYSIS ==========")
print(result["skills_analysis"])


# Basic validation
assert result["demand_analysis"]["total_postings"] == 3

assert result["compensation_analysis"]["salary_groups"] == []

assert result["skills_analysis"]["skills"][0]["skill"] == "sql"

print("\nAll local analysis tests passed!")
