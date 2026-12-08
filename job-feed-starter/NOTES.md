# NOTES
- Broke: experience parsing took the last number in ranges, and city aliases/duplicate keys were case-sensitive, hiding valid fresher posts.
- Changed: parse the lowest experience number, normalize cities and dedupe keys, filter before deduping, then added sorted `search()` and Flask `GET /jobs`.
- Dropped: URL-based deduplication because tracking parameters made identical listings look different; I also avoided adding a database/heavier framework for this small feed.
- Limit: the repository is public, but I could not deploy the Flask service because this environment has no authenticated hosting account or deployment CLI.
