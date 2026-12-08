# Job Feed API

A lightweight Python REST API that cleans, normalizes, deduplicates,
and filters job postings, with a focus on fresher-friendly opportunities.

Developed as part of the Beep Engineering Hiring Assessment
(Backend Track), using the provided dataset of 325 fictional job postings.

## Features

- Fresher eligibility based on minimum required experience.
- Case-insensitive city and job title filtering.
- City alias normalization (e.g., Bangalore to Bengaluru).
- Duplicate detection using normalized company, title, and city.
- Newest-first search results with newest matching duplicate retention.
- Optional inclusion of experienced job postings.
- Backward compatibility with the original fresher feed.
- REST API with automatic Swagger and OpenAPI documentation.
- Request parameter validation.
- Non-mutating search operations.
- 40 automated unit, regression, and integration tests.
- Verified dependency installation in a fresh virtual environment.

## Bug Fixes

| Issue | Resolution |
|---|---|
| Incorrect experience range handling | Extracted the minimum experience from ranges such as `0-2 yrs` and `1-3 years`. |
| Case-sensitive city normalization | Applied case-insensitive normalization, whitespace handling, and city alias resolution. |
| Incorrect duplicate detection | Normalized company, title, and city before generating duplicate keys. |

All three original tests pass without modifying the supplied test file.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core application and business logic |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Pytest | Unit, regression, and integration testing |
| HTTPX2 | HTTP integration testing |
| Swagger / OpenAPI | Interactive API documentation |
| JSON | Source dataset |

## Project Structure

```text
job-feed-api/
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
- Git (for cloning the repository)

### 1. Clone the repository

```bash
git clone https://github.com/sourabhsajane/job-feed-api.git
cd job-feed-api
```

### 2. Create a virtual environment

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

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

Direct application and testing dependencies are pinned to
specific versions in `requirements.txt`.

Verify dependency compatibility:

```bash
python -m pip check
```

Expected output:

```text
No broken requirements found.
```

### 4. Start the application

```bash
python -m uvicorn jobfeed.api:app --reload
```

The application will be available at:

- API: [http://127.0.0.1:8000/jobs](http://127.0.0.1:8000/jobs)
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- OpenAPI specification: [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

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

Blank city and search parameters are treated as absent filters.

### Example Requests

| Request | Description |
|---|---|
| `/jobs` | All unique fresher jobs returned by search |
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

## Core Functions

### fresher_feed(jobs)

Returns unique fresher-eligible job postings using the original
starter implementation's processing order.

The function removes duplicates before filtering by fresher
eligibility and returns records with normalized city names.

This behaviour is preserved for backward compatibility.

### search(jobs, city=None, role_contains=None, fresher_only=True)

Returns unique matching job postings with optional city,
job title, and fresher eligibility filters.

The function filters matching records before deduplication,
sorts them newest first, and retains the newest matching
record for each duplicate identity.

The HTTP endpoint uses this function.

Both functions return new result dictionaries without
modifying the original job records.

## Data Processing

### Original Fresher Feed

The `fresher_feed()` pipeline follows these steps:

1. Remove duplicates using normalized company, title, and city.
2. Filter jobs by fresher eligibility.
3. Normalize city names in the returned records.

The original processing order is preserved to maintain
backward compatibility with the starter implementation.

### Search Pipeline

The `search()` pipeline follows these steps:

1. Normalize incoming search parameters.
2. Apply fresher eligibility filtering when enabled.
3. Normalize city names and apply search filters.
4. Create independent result records.
5. Sort matching jobs by posting date in descending order.
6. Remove duplicates while retaining the newest matching record.

### Deduplication Behaviour

Duplicate identity is determined using normalized values of:

- Company
- Job title
- City

URL tracking parameters do not affect duplicate identity
because URLs are not part of the duplicate key.

The original fresher feed removes duplicates before applying
eligibility filtering. The new search function filters first,
allowing an eligible posting to be retained even when another
record with the same duplicate identity requires more experience.

For example, consider two records for the same company,
job title, and city:

| Record | Experience |
|---|---|
| First occurrence | 3-5 years |
| Second occurrence | 0-2 years |

The original `fresher_feed()` retains the first occurrence
during deduplication and subsequently excludes it.

The `search()` function filters out the experienced-only
record first and retains the eligible fresher posting.

This difference is intentional and covered by regression tests.

### Dataset Results

The following counts were verified locally using the supplied
dataset and the corrected implementation.

| Metric | Records |
|---|---:|
| Original job postings | 325 |
| Unique jobs across all experience levels | 231 |
| Fresher jobs returned by `fresher_feed()` | 164 |
| Fresher jobs returned by `search()` | 176 |
| Additional eligible jobs retained by search | 12 |

The `/jobs` endpoint returns 176 unique fresher opportunities
by default.

All 325 supplied records were also checked for missing, null,
empty, or non-string values in the following fields:

- `experience`
- `city`
- `title`
- `company`
- `posted_on`
- `url`

No invalid values were found in these fields.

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
| Search unit and regression tests | 23/23 |
| API integration tests | 14/14 |
| **Total** | **40/40** |

Test summary:

```text
Total tests: 40
Passed:      40
Failed:      0
Warnings:    0
```

All three original assessment tests were preserved.
An additional 37 tests were implemented to verify search
functionality, API behaviour, and backward compatibility.

Execution time may vary depending on the system,
environment, and runtime conditions.

### Clean Environment Verification

The project was tested in both the original development
environment and a separately created virtual environment
on Windows using Python 3.13.3.

| Verification | Result |
|---|---|
| Fresh virtual environment creation | Successful |
| Installation from requirements.txt | Successful |
| Dependency compatibility check | No broken requirements |
| Original assessment tests | 3/3 passed |
| Search and regression tests | 23/23 passed |
| API integration tests | 14/14 passed |
| Total automated tests | 40/40 passed |
| Failed tests | 0 |
| Test warnings | 0 |

All 40 tests passed without warnings in both environments.

The clean installation verified that the project does not
depend on packages installed only in the original development
environment. FastAPI TestClient integration with HTTPX2 was
also verified through the API test suite.

Repeated test runs in the fresh environment produced
consistent passing results.

### Test Coverage Areas

- Minimum experience extraction and fresher eligibility.
- Case-insensitive city and job title matching.
- City alias normalization.
- Individual and combined search filters.
- Duplicate detection and newest duplicate retention.
- Newest-first chronological sorting.
- Empty search parameters and unmatched queries.
- Inclusion of experienced job postings.
- Input data integrity and independent result dictionaries.
- Original fresher feed processing order.
- Search retention of eligible duplicate postings.
- HTTP response status and JSON response structure.
- Invalid query parameter handling.

## Complexity Analysis

Let `n` represent the total number of jobs and `k`
represent the number of matching jobs before deduplication.

### Search Complexity

| Operation | Time Complexity |
|---|---|
| Filtering | O(n) |
| Sorting | O(k log k) |
| Deduplication | O(k) average |
| Overall | O(n + k log k) |

Auxiliary space complexity: O(k).

The original `fresher_feed()` uses set-based deduplication
and filtering, with average time complexity of O(n)
and auxiliary space complexity of O(n).

These estimates assume bounded field lengths and
average-case hash set operations.

## Engineering Decisions

- Used FastAPI for lightweight API development, request validation,
  and automatic documentation.
- Separated business logic from HTTP request handling to support
  independent testing and maintainability.
- Loaded the static dataset once to avoid repeated disk reads
  for each API request.
- Used set-based duplicate detection for efficient lookups.
- Applied ISO date string sorting to avoid unnecessary
  date conversions.
- Preserved the original `fresher_feed()` processing order
  for backward compatibility.
- Applied filtering before deduplication in `search()` to prevent
  experienced-only duplicate records from hiding eligible
  fresher opportunities.
- Normalized city names in returned records without modifying
  the original dataset.
- Replaced HTTPX with HTTPX2 after encountering a deprecation
  warning during API integration testing.
- Preserved all original assessment tests and added targeted
  regression tests for the different deduplication behaviours.
- Verified dependency installation and the complete test suite
  in a fresh virtual environment.
- Excluded virtual environments, Python caches, and temporary
  testing files from version control.
- Avoided introducing a database, external caching infrastructure,
  or unnecessary architectural complexity for a small static dataset.

## Limitations

- Dataset changes require an application restart.
- Duplicate identity is based on company, title, and city,
  which may merge distinct openings with identical attributes.
- Date sorting assumes consistently formatted ISO dates.
- Core job fields are expected to contain valid strings.
  The supplied dataset was validated against this assumption.
- The original fresher feed and search function intentionally
  use different processing orders and may return different
  numbers of results.
- The API is designed for the supplied dataset and does not
  include pagination, authentication, or persistent storage.
- The API has been tested locally and is not publicly hosted.
- Clean installation was verified on Windows with Python 3.13.3;
  Linux and macOS execution has not been independently verified.
- Direct dependencies are pinned, but transitive dependencies
  are resolved during installation.
- All local tests pass; external hidden tests have not been verified.

## Assessment Reference

See [ISSUE.md](ISSUE.md) for the original assessment requirements
and [NOTES.md](NOTES.md) for implementation notes and trade-offs.

## Author

**Sourabh Sajane**

Beep Engineering Hiring Assessment | Backend Track
