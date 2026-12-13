from services.deduplication import deduplicate_jobs

jobs = [
    {
        "job_id": "101",
        "title": "Data Analyst",
        "company": "Infosys",
        "location": "Bangalore"
    },
    {
        "job_id": "101",
        "title": "Data Analyst",
        "company": "Infosys",
        "location": "Bangalore"
    },
    {
        "job_id": "102",
        "title": "Python Developer",
        "company": "TCS",
        "location": "Pune"
    },
    {
        "job_id": "103",
        "title": "Data Analyst",
        "company": "Infosys",
        "location": "Bangalore"
    }
]

unique_jobs = deduplicate_jobs(jobs)

print("Original jobs:", len(jobs))
print("Unique jobs:", len(unique_jobs))

for job in unique_jobs:
    print(job["job_id"], job["title"], job["company"])

assert len(unique_jobs) == 2

print("\nDeduplication test passed!")
