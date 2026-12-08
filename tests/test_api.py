
"""Integration tests for the Job Feed REST API."""

import pytest
from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_jobs_endpoint_returns_json(client):
    response = client.get("/jobs")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith(
        "application/json"
    )
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0


def test_default_endpoint_returns_only_fresher_jobs(client):
    response = client.get("/jobs")

    assert response.status_code == 200
    assert response.json()
    assert all(is_fresher(job) for job in response.json())


def test_combined_city_and_role_filters(client):
    response = client.get(
        "/jobs",
        params={"city": "Pune", "q": "analyst"},
    )

    assert response.status_code == 200

    jobs = response.json()

    assert jobs
    assert all(job["city"] == "Pune" for job in jobs)
    assert all("analyst" in job["title"].casefold() for job in jobs)


def test_city_filter_is_case_insensitive(client):
    normal = client.get("/jobs", params={"city": "Pune"})
    uppercase = client.get("/jobs", params={"city": "PUNE"})

    assert normal.status_code == uppercase.status_code == 200
    assert normal.json()
    assert normal.json() == uppercase.json()


def test_city_aliases_return_identical_results(client):
    bangalore = client.get(
        "/jobs", params={"city": "Bangalore"}
    )
    bengaluru = client.get(
        "/jobs", params={"city": "Bengaluru"}
    )

    assert bangalore.status_code == bengaluru.status_code == 200
    assert bangalore.json()
    assert bangalore.json() == bengaluru.json()


def test_role_filter_is_case_insensitive(client):
    lowercase = client.get("/jobs", params={"q": "analyst"})
    uppercase = client.get("/jobs", params={"q": "ANALYST"})

    assert lowercase.status_code == uppercase.status_code == 200
    assert lowercase.json()
    assert lowercase.json() == uppercase.json()


def test_experienced_jobs_can_be_included(client):
    response = client.get(
        "/jobs", params={"fresher_only": "false"}
    )

    assert response.status_code == 200
    assert any(not is_fresher(job) for job in response.json())


def test_jobs_are_sorted_newest_first(client):
    response = client.get("/jobs")

    assert response.status_code == 200

    dates = [job["posted_on"] for job in response.json()]

    assert dates
    assert dates == sorted(dates, reverse=True)


def test_response_contains_no_duplicate_jobs(client):
    response = client.get("/jobs")

    assert response.status_code == 200

    jobs = response.json()

    keys = [
        (
            job["company"].strip().casefold(),
            job["title"].strip().casefold(),
            job["city"].strip().casefold(),
        )
        for job in jobs
    ]

    assert len(keys) == len(set(keys))


@pytest.mark.parametrize(
    "params",
    [
        {"city": "InvalidCity"},
        {"q": "nonexistent-role-xyz"},
    ],
)
def test_no_matching_jobs_returns_empty_array(client, params):
    response = client.get("/jobs", params=params)

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_boolean_returns_validation_error(client):
    response = client.get(
        "/jobs", params={"fresher_only": "invalid"}
    )

    assert response.status_code == 422


def test_blank_query_parameters_are_ignored(client):
    default = client.get("/jobs")
    blank = client.get(
        "/jobs", params={"city": "", "q": ""}
    )

    assert default.status_code == blank.status_code == 200
    assert default.json() == blank.json()


def test_response_contains_required_job_fields(client):
    response = client.get("/jobs")

    assert response.status_code == 200

    required_fields = {
        "id",
        "title",
        "company",
        "city",
        "experience",
        "posted_on",
        "url",
    }

    assert response.json()
    assert all(
        required_fields.issubset(job)
        for job in response.json()
    )
