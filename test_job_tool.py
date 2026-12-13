from tools.job_search import search_job_postings

result = search_job_postings.invoke({
    "role": "Data Analyst",
    "location": "Bangalore",
    "page": 1
})

print("Total matching jobs:", result["total_count"])
print("Fetched jobs:", result["fetched_count"])
print("Unique jobs:", result["unique_count"])

if result["jobs"]:
    print("\nFirst job:")
    print(result["jobs"][0])
