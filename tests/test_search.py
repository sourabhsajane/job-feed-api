
"""Unit tests for job search and filtering behavior."""

from copy import deepcopy

import pytest

from jobfeed.feed import search


@pytest.fixture
def jobs():
    return [
        {
            "id": "J001",
            "title": "Data Analyst",
            "company": "Acme Labs",
            "city": "PUNE",
            "experience": "0-2 yrs",
            "posted_on": "2026-11-10",
            "url": "https://example.com/1",
        },
        {
            "id": "J002",
            "title": "Java Developer",
            "company": "Tech Labs",
            "city": "bangalore",
            "experience": "1-3 years",
            "posted_on": "2026-11-15",
            "url": "https://example.com/2",
        },
        {
            "id": "J003",
            "title": "Senior Developer",
            "company": "Orbit Tech",
            "city": "Pune",
            "experience": "3-5 years",
            "posted_on": "2026-11-20",
            "url": "https://example.com/3",
        },
        {
            "id": "J004",
            "title": "DATA ANALYST",
            "company": "ACME LABS",
            "city": "pune",
            "experience": "0-2 yrs",
            "posted_on": "2026-11-18",
            "url": "https://example.com/1?utm_source=feed",
        },
    ]


def test_default_search_returns_only_fresher_jobs(jobs):
    results = search(jobs)

    assert {job["id"] for job in results} == {"J002", "J004"}


def test_search_includes_experienced_jobs_when_requested(jobs):
    results = search(jobs, fresher_only=False)

    assert {job["id"] for job in results} == {
        "J002", "J003", "J004"
    }


@pytest.mark.parametrize("city", ["Pune", "PUNE", "pune", " Pune "])
def test_city_filter_is_case_insensitive(jobs, city):
    results = search(jobs, city=city)

    assert len(results) == 1
    assert results[0]["city"] == "Pune"
    assert results[0]["id"] == "J004"


@pytest.mark.parametrize("city", ["Bangalore", "Bengaluru", "BANGALORE"])
def test_city_alias_resolution(jobs, city):
    results = search(jobs, city=city)

    assert len(results) == 1
    assert results[0]["id"] == "J002"
    assert results[0]["city"] == "Bengaluru"


@pytest.mark.parametrize("keyword", ["analyst", "ANALYST", "nalys"])
def test_role_filter_supports_partial_case_insensitive_matching(
    jobs, keyword
):
    results = search(jobs, role_contains=keyword)

    assert len(results) == 1
    assert results[0]["id"] == "J004"


def test_combined_city_and_role_filters(jobs):
    results = search(jobs, city="Pune", role_contains="analyst")

    assert len(results) == 1
    assert results[0]["id"] == "J004"


def test_results_are_sorted_newest_first(jobs):
    results = search(jobs, fresher_only=False)

    assert [job["id"] for job in results] == [
        "J003", "J004", "J002"
    ]


def test_deduplication_retains_newest_record(jobs):
    results = search(jobs, role_contains="analyst")

    assert len(results) == 1
    assert results[0]["id"] == "J004"
    assert results[0]["posted_on"] == "2026-11-18"


def test_no_matching_city_returns_empty_list(jobs):
    assert search(jobs, city="InvalidCity") == []


def test_no_matching_role_returns_empty_list(jobs):
    assert search(jobs, role_contains="astronaut") == []


def test_empty_dataset():
    assert search([]) == []


def test_blank_filters_are_ignored(jobs):
    assert search(jobs, city=" ", role_contains=" ") == search(jobs)


def test_search_does_not_modify_original_data(jobs):
    original = deepcopy(jobs)

    search(jobs, fresher_only=False)

    assert jobs == original


def test_search_returns_independent_records(jobs):
    results = search(jobs)

    results[0]["title"] = "Modified title"

    assert all(job["title"] != "Modified title" for job in jobs)

def test_fresher_feed_preserves_original_deduplication_order():
    from jobfeed.feed import fresher_feed

    jobs = [
        {
            "company": "Acme Labs",
            "title": "Java Developer",
            "city": "Pune",
            "experience": "3-5 years",
            "posted_on": "2026-11-10",
        },
        {
            "company": "Acme Labs",
            "title": "Java Developer",
            "city": "Pune",
            "experience": "0-2 years",
            "posted_on": "2026-11-12",
        },
    ]

    assert fresher_feed(jobs) == []


def test_search_retains_eligible_duplicate():
    from jobfeed.feed import search

    jobs = [
        {
            "company": "Acme Labs",
            "title": "Java Developer",
            "city": "Pune",
            "experience": "3-5 years",
            "posted_on": "2026-11-10",
        },
        {
            "company": "Acme Labs",
            "title": "Java Developer",
            "city": "Pune",
            "experience": "0-2 years",
            "posted_on": "2026-11-12",
        },
    ]

    results = search(jobs)

    assert len(results) == 1
    assert results[0]["experience"] == "0-2 years"
    assert results[0]["posted_on"] == "2026-11-12"