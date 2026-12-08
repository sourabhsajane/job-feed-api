
"""REST API for searching the job feed."""

from pathlib import Path

from fastapi import FastAPI, Query

from jobfeed.feed import load, search


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(
    title="Job Feed API",
    description=(
        "Search and discover unique job postings by city, "
        "role and fresher eligibility."
    ),
    version="1.0.0",
)

# Load the dataset once instead of reading it on every request.
JOBS = load(DATA_PATH)


@app.get("/jobs", tags=["Jobs"], summary="Search job postings")
def get_jobs(
    city: str | None = Query(
        default=None,
        description="City name, including supported aliases.",
    ),
    q: str | None = Query(
        default=None,
        description="Case-insensitive job title keyword.",
    ),
    fresher_only: bool = Query(
        default=True,
        description="Return only jobs accepting 0 or 1 years of experience.",
    ),
) -> list[dict]:
    """Return unique matching jobs, sorted newest first."""
    return search(
        JOBS,
        city=city,
        role_contains=q,
        fresher_only=fresher_only,
    )
