# Engineering Notes
- Fixed experience parsing to use the minimum value in ranges instead of the maximum.
- Fixed case-sensitive city normalization and added whitespace handling.
- Fixed duplicate detection using normalized company, title, and city keys.
- Implemented case-insensitive search with optional fresher filtering and newest-first sorting.
- Built a FastAPI endpoint with query validation and automatic Swagger documentation.
- Replaced redundant fresher-feed logic with the shared search function.
- Removed HTTPX after a deprecation warning and switched to HTTPX2.
- Preserved all original tests and added 35 tests; all 38 pass locally without warnings.
- Trade-offs: static in-memory dataset, composite duplicate identity, and unverified hidden tests.
