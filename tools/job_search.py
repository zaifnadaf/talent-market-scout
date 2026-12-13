
from langchain_core.tools import tool

from services.adzuna import search_jobs
from services.deduplication import deduplicate_jobs


@tool
def search_job_postings(role: str, location: str, page: int = 1) -> dict:
    """
    Search real job postings using the Adzuna API.

    Args:
        role: Job title or role to search for.
        location: City or region to search in.
        page: Results page number.

    Returns:
        Job posting count and deduplicated job postings.
    """

    response = search_jobs(
        role=role,
        location=location,
        page=page,
        results_per_page=50
    )

    unique_jobs = deduplicate_jobs(response["jobs"])

    return {
        "role": role,
        "location": location,
        "total_count": response["total_count"],
        "fetched_count": len(response["jobs"]),
        "unique_count": len(unique_jobs),
        "jobs": unique_jobs
    }
