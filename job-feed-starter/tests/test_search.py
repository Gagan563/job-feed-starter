from jobfeed.feed import load, search, fresher_feed
from app import create_app

JOBS = [
    {"id": "A", "title": "Data Analyst", "company": "Acme", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-01", "url": "u1"},
    {"id": "B", "title": "Backend Developer", "company": "Zed", "city": "Bangalore", "experience": "Fresher", "posted_on": "2026-11-10", "url": "u2"},
    {"id": "C", "title": "Senior Analyst", "company": "Old", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-20", "url": "u3"},
    {"id": "D", "title": "Business Analyst", "company": "New", "city": "PUNE", "experience": "1-3 years", "posted_on": "2026-11-15", "url": "u4"},
]

def test_search_filters_and_sorts_newest_first():
    r = search(JOBS, city="Pune", role_contains="analyst")
    assert [j["id"] for j in r] == ["D", "A"]

def test_city_alias_and_case():
    assert [j["id"] for j in search(JOBS, city="bengaluru")] == ["B"]
    assert [j["id"] for j in search(JOBS, city="BANGALORE")] == ["B"]

def test_fresher_only_false_includes_experienced():
    assert [j["id"] for j in search(JOBS, city="Pune", fresher_only=False)] == ["C", "D", "A"]

def test_no_filters_returns_full_fresher_feed():
    assert len(search(JOBS)) == len(fresher_feed(JOBS)) == 3

def test_real_data_is_sorted_and_clean():
    r = search(load())
    dates = [j["posted_on"] for j in r]
    assert dates == sorted(dates, reverse=True)
    assert all(j["city"] == j["city"].title() or j["city"] == "Remote" for j in r)

def test_api():
    c = create_app(JOBS).test_client()
    r = c.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    assert [j["id"] for j in r.get_json()] == ["D", "A"]
    assert len(c.get("/jobs?fresher_only=false").get_json()) == 4

def test_senior_duplicate_does_not_hide_fresher_post():
    senior = {"id": "S", "title": "Backend Engineer", "company": "Zed", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-19", "url": "s"}
    fresher = {"id": "F", "title": "Backend Engineer", "company": "Zed", "city": "pune", "experience": "0-1 years", "posted_on": "2026-11-14", "url": "f"}
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["F"]
