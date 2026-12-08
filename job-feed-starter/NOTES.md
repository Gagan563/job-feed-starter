# NOTES
- Broke: `normalize_city` matched aliases case-sensitively ("bangalore" worked, "Bangalore" did not).
- Broke: `min_years` took the LAST number, so "0-2 yrs" -> 2 and "1-3 years" -> 3, hiding real fresher posts. Now takes the lowest number.
- Broke: `dedupe` was case-sensitive and compared raw cities ("pune" vs "Pune", "bangalore" vs "Bengaluru"). Now compares casefolded values with normalized cities; URL is not in the key, so utm params don't matter.
- Found extra: `fresher_feed` deduped before filtering, so a senior post could hide a fresher post with the same company/title/city. Now it filters first, then dedupes.
- Added `search(jobs, city, role_contains, fresher_only=True)` (city alias/case-insensitive, title substring, newest first) and Flask `GET /jobs?city=&q=` (`app.py`, optional `fresher_only=false`).
- Also made `load()` default path independent of the working directory. Added tests in `tests/test_search.py`; existing tests untouched.
- Threw away: a URL-based dedupe key (hid distinct posts), and a heavier framework/DB for the API.
- Limits: not deployed from my side yet; the data has odd rows (e.g. "Senior" titles marked Fresher) which I did not filter; `q` searches title only, not company.
