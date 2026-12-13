def deduplicate_jobs(jobs: list[dict]) -> list[dict]:
    """Remove duplicate jobs using ID or fallback fields."""

    unique_jobs = []
    seen_ids = set()
    seen_fallback_keys = set()

    for job in jobs:
        job_id = str(job.get("job_id") or "").strip()

        title = (job.get("title") or "").strip().lower()
        company = (job.get("company") or "").strip().lower()
        location = (job.get("location") or "").strip().lower()

        # Primary deduplication using job ID
        if job_id and job_id in seen_ids:
            continue

        # Fallback only when all identifying fields exist
        fallback_key = None

        if title and company and location:
            fallback_key = (title, company, location)

            if fallback_key in seen_fallback_keys:
                continue

        if job_id:
            seen_ids.add(job_id)

        if fallback_key:
            seen_fallback_keys.add(fallback_key)

        unique_jobs.append(job)

    return unique_jobs
