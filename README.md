
# Job Feed API

A lightweight Python REST API that cleans, normalizes, deduplicates,
and filters job postings, with a focus on fresher-friendly opportunities.

Developed as part of the Beep Engineering Hiring Assessment
(Backend Track), using the provided dataset of 325 fictional job postings.

## Features

- Fresher eligibility based on minimum required experience.
- Case-insensitive city and job title filtering.
- City alias normalization (e.g., Bangalore to Bengaluru).
- Duplicate detection using company, title, and city.
- Newest-first sorting with newest duplicate retention.
- Optional inclusion of experienced job postings.
- REST API with automatic Swagger and OpenAPI documentation.
- Request parameter validation.
- Non-mutating search operations.
- 38 automated unit and integration tests.

## Bug Fixes

| Issue | Resolution |
|---|---|
| Incorrect experience range handling | Extracted the minimum experience from ranges such as `0-2 yrs` and `1-3 years`. |
| Case-sensitive city normalization | Applied case-insensitive normalization and city alias resolution. |
| Incorrect duplicate detection | Normalized company, title, and city before generating duplicate keys. |

All three original tests pass without modifying the supplied test file.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core application and business logic |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Pytest | Unit and integration testing |
| HTTPX2 | HTTP integration testing |
| Swagger / OpenAPI | Interactive API documentation |
| JSON | Source dataset |

## Project Structure

```text
job-feed-starter/
├── data/
│   └── jobs.json
├── jobfeed/
│   ├── __init__.py
│   ├── feed.py
│   └── api.py
├── tests/
│   ├── test_feed.py
│   ├── test_search.py
│   └── test_api.py
├── .gitignore
├── requirements.txt
├── ISSUE.md
├── NOTES.md
└── README.md
```

The business logic is kept separate from the HTTP layer,
allowing search functionality to be tested independently
of the web framework.

## Getting Started

### Prerequisites

- Python 3.13 (tested with Python 3.13.3)
- pip

### 1. Create a virtual environment

```bash
python -m venv .venv
```

Activate the virtual environment.

Windows (Command Prompt):

```cmd
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Start the application

```bash
python -m uvicorn jobfeed.api:app --reload
```

The application will be available at:

- API: http://127.0.0.1:8000/jobs
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI specification: http://127.0.0.1:8000/openapi.json

## API Reference

### GET /jobs

Returns unique matching job postings as a JSON array,
sorted by posting date in descending order.

### Query Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| city | string | None | Case-insensitive city filter with alias support |
| q | string | None | Case-insensitive partial job title search |
| fresher_only | boolean | true | Restrict results to jobs accepting 0 or 1 years of experience |

### Example Requests

| Request | Description |
|---|---|
| `/jobs` | All unique fresher jobs |
| `/jobs?city=Pune` | Fresher jobs in Pune |
| `/jobs?q=developer` | Search developer roles |
| `/jobs?city=Pune&q=analyst` | Search analyst roles in Pune |
| `/jobs?city=Bangalore` | Search using a city alias |
| `/jobs?fresher_only=false` | Include all experience levels |

### Example Response

Request:

```http
GET /jobs?city=Pune&q=analyst
```

Response: `200 OK`

```json
[
  {
    "id": "J156",
    "title": "Data Analyst",
    "company": "Acme Labs",
    "city": "Pune",
    "experience": "0-2 yrs",
    "posted_on": "2026-11-13",
    "url": "https://jobs.example.com/156"
  }
]
```

### HTTP Status Codes

| Status | Description |
|---|---|
| 200 OK | Successful request |
| 422 Unprocessable Entity | Invalid query parameter value |

A valid search with no matching jobs returns `200 OK`
with an empty JSON array.

## Data Processing

The search pipeline follows these steps:

1. Normalize incoming search parameters.
2. Filter jobs by fresher eligibility.
3. Normalize city names and apply search filters.
4. Create independent result records.
5. Sort matching jobs by posting date.
6. Remove duplicates while retaining the newest matching record.

### Dataset Results

| Metric | Records |
|---|---:|
| Original job postings | 325 |
| Unique jobs across all experience levels | 231 |
| Unique fresher-eligible jobs | 176 |

## Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

For a concise result:

```bash
python -m pytest -q
```

### Verified Test Results

| Test Suite | Passed |
|---|---:|
| Original assessment tests | 3/3 |
| Search unit tests | 21/21 |
| API integration tests | 14/14 |
| Total | 38/38 |

Latest local test result:

```text
38 passed in 1.08s
```

The tests cover filtering, normalization, duplicate handling,
chronological sorting, invalid parameters, empty results,
response structure, and input data integrity.

## Complexity Analysis

Let `n` represent the total number of jobs and `k`
represent the number of matching jobs before deduplication.

| Operation | Time Complexity |
|---|---|
| Filtering | O(n) |
| Sorting | O(k log k) |
| Deduplication | O(k) average |
| Overall | O(n + k log k) |

Auxiliary space complexity: O(k).

These estimates assume bounded field lengths.

## Engineering Decisions

- Used FastAPI for lightweight API development and automatic documentation.
- Separated business logic from HTTP request handling.
- Loaded the static dataset once to avoid repeated disk reads.
- Used set-based duplicate detection for efficient lookups.
- Applied ISO date string sorting to avoid unnecessary date conversions.
- Reused the search function in the fresher feed.
- Preserved the original assessment tests.
- Avoided introducing a database or external caching infrastructure
  for a small static dataset.

## Limitations

- Dataset changes require an application restart.
- Duplicate identity is based on company, title, and city,
  which may merge distinct openings with identical attributes.
- Date sorting assumes consistently formatted ISO dates.
- The API is designed for the supplied dataset and does not
  include pagination, authentication, or persistent storage.
- Local tests pass; external hidden tests have not been verified.

## Assessment Reference

See [ISSUE.md](ISSUE.md) for the original assessment requirements
and [NOTES.md](NOTES.md) for implementation notes and trade-offs.

## Author

**Sourabh Sajane**

Beep Engineering Hiring Assessment — Backend Track
