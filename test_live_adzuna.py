
from services.adzuna import search_jobs

try:
    result = search_jobs(
        role="Data Analyst",
        location="Bangalore",
        page=1,
        results_per_page=10
    )

    print("Total matching jobs:", result["total_count"])
    print("Jobs fetched:", len(result["jobs"]))

    for index, job in enumerate(result["jobs"], start=1):
        print(f"\nJob {index}")
        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Salary:", job["salary_min"], "-", job["salary_max"])
        print("URL:", job["url"])

except Exception as error:
    print("API Error:", error)
