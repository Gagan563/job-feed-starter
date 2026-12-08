"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

_DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=_DEFAULT_PATH):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    # Aliases are matched case-insensitively ("Bangalore", "bangalore", "BANGALORE").
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # "0-2 yrs", "1-3 years", "0 to 1 year": the lowest number is the minimum.
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _key_part(value):
    return " ".join((value or "").split()).casefold()

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    Case and extra spaces are ignored, and cities are compared after
    normalizing ("bangalore" == "Bengaluru"). The URL is not part of the key,
    so tracking params like ?utm_source=feed cannot create a false duplicate.
    First occurrence wins.
    """
    seen, out = set(), []
    for j in jobs:
        k = (_key_part(j["company"]), _key_part(j["title"]), _key_part(normalize_city(j["city"])))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    # Filter first, then dedupe: otherwise a senior post listed before a fresher
    # post with the same company/title/city would swallow it.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean the jobs, filter them, and return them newest first.

    city: matched after normalizing, case-insensitive ("bangalore" finds Bengaluru).
    role_contains: case-insensitive substring of the job title.
    fresher_only: keep only posts that accept 0 or 1 years (default True).
    """
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if city and city.strip():
        want = _key_part(normalize_city(city))
        results = [j for j in results if _key_part(j["city"]) == want]

    if role_contains and role_contains.strip():
        needle = " ".join(role_contains.split()).casefold()
        results = [j for j in results if needle in _key_part(j["title"])]

    # ISO dates (YYYY-MM-DD) sort correctly as strings. Two stable sorts:
    # id ascending first, then date descending, so ties keep a fixed order.
    results.sort(key=lambda j: j.get("id", ""))
    results.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return results
