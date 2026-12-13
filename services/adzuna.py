import requests

from config.settings import (
    ADZUNA_APP_ID,
    ADZUNA_APP_KEY,
    ADZUNA_COUNTRY
)


BASE_URL = "https://api.adzuna.com/v1/api/jobs"


class AdzunaAPIError(Exception):
    """Custom exception for Adzuna API errors."""
    pass



def normalize_job(raw: dict) -> dict:
    """Convert Adzuna response into standard job format."""

    company = raw.get("company") or {}
    job_location = raw.get("location") or {}

    return {
        "job_id": str(raw.get("id", "")),
        "title": raw.get("title"),
        "company": company.get("display_name"),
        "location": job_location.get("display_name"),
        "description": raw.get("description"),
        "url": raw.get("redirect_url"),
        "posted_date": raw.get("created"),

        # Salary information
        "salary_min": raw.get("salary_min"),
        "salary_max": raw.get("salary_max"),
        "salary_currency": raw.get("salary_currency"),
        "salary_period": raw.get("salary_period"),
        "salary_is_predicted": raw.get("salary_is_predicted"),

        # Job details
        "category": (raw.get("category") or {}).get("label"),
        "contract_type": raw.get("contract_type"),
        "contract_time": raw.get("contract_time")
    }


def search_jobs(
    role: str,
    location: str,
    page: int = 1,
    results_per_page: int = 50,
    country: str = None
) -> dict:
    """Fetch real job postings from Adzuna."""

    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        raise AdzunaAPIError("Adzuna API credentials are missing.")

    if not role.strip() or not location.strip():
        raise ValueError("Role and location are required.")

    # Use the specified country, or infer it from the location.
    if not country:
        location_lower = location.lower()

        if any(
            term in location_lower
            for term in ["texas", "usa", "united states", "america"]
        ):
            country = "us"
        else:
            country = ADZUNA_COUNTRY

    results_per_page = min(max(results_per_page, 1), 50)

    url = f"{BASE_URL}/{country}/search/{page}"

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "what": role,
        "where": location,
        "results_per_page": results_per_page,
        "content-type": "application/json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.RequestException as exc:
        raise AdzunaAPIError(
            f"API request failed: {exc}"
        ) from exc

    except ValueError as exc:
        raise AdzunaAPIError(
            "Invalid JSON response from Adzuna."
        ) from exc

    jobs = [
        normalize_job(job)
        for job in data.get("results", [])
    ]

    return {
        "total_count": data.get("count", 0),
        "page": page,
        "jobs": jobs
    }
