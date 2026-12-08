"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    """Load job records from a JSON file."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city: str) -> str:
    """Normalize city names and resolve aliases case-insensitively."""
    normalized = city.strip().casefold()
    return CITY_ALIASES.get(normalized, normalized.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs: list[dict]) -> list[dict]:
    """Remove duplicate jobs using normalized company, title and city."""
    seen: set[tuple[str, str, str]] = set()
    unique_jobs: list[dict] = []

    for job in jobs:
        key = (
            job["company"].strip().casefold(),
            job["title"].strip().casefold(),
            normalize_city(job["city"]).casefold(),
        )

        if key not in seen:
            seen.add(key)
            unique_jobs.append(job)

    return unique_jobs
def fresher_feed(jobs: list[dict]) -> list[dict]:
    """Return unique fresher jobs, preserving the original feed behaviour."""
    return [
        dict(job, city=normalize_city(job["city"]))
        for job in dedupe(jobs)
        if is_fresher(job)
    ]


def search(
    jobs: list[dict],
    city: str | None = None,
    role_contains: str | None = None,
    fresher_only: bool = True,
) -> list[dict]:
    """Search unique jobs by city and role, sorted newest first.

    City and role matching are case-insensitive.
    By default, only fresher-eligible jobs are returned.
    The original job records are not modified.
    """
    city_filter = (
        normalize_city(city).casefold()
        if city and city.strip()
        else None
    )

    role_filter = (
        role_contains.strip().casefold()
        if role_contains
        else ""
    )

    matches: list[dict] = []

    for job in jobs:
        if fresher_only and not is_fresher(job):
            continue

        normalized_city = normalize_city(job["city"])

        if city_filter and normalized_city.casefold() != city_filter:
            continue

        if role_filter and role_filter not in job["title"].casefold():
            continue

        matches.append(dict(job, city=normalized_city))

    matches.sort(
        key=lambda job: job.get("posted_on") or "",
        reverse=True,
    )

    return dedupe(matches)

