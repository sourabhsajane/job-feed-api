# Engineering Notes
- Fixed experience parsing to use the minimum value in experience ranges.
- Fixed case-sensitive city normalization, whitespace handling and duplicate detection.
- Implemented case-insensitive search with optional fresher filtering and newest-first sorting.
- Preserved the original fresher_feed dedupe-before-filter behaviour for backward compatibility.
- Search filters before deduplication, retaining 176 fresher jobs versus 164 in fresher_feed; output cities are normalized.
- Built a FastAPI endpoint with query validation and automatic Swagger documentation.
- Replaced HTTPX with HTTPX2 after encountering a deprecation warning.
- Preserved original tests and added 37 tests; all 40 pass locally without warnings.
- Trade-offs: static dataset, composite duplicate identity and unverified hidden tests.