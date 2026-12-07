### Fixed
- **The hub no longer reads whole tables as Immortal Barons packets pile up**
  (#186). On 2026-12-06 prod spent about 85% of its time waiting on the disk:
  processing runs had grown from 2 s to 40 s, and clients waited up to a minute
  per request. Three new indexes on `packets` cover the per-board packet lookup
  behind every download, each processing run's unprocessed packets, and the
  league status page's per-board history. League pages are 10x faster on a
  copy of prod's database.
- **The hub keeps SQLite's query-planner statistics current** (#186). It runs a
  bounded `ANALYZE` at startup and daily, after the retention pass. Without statistics SQLite
  had picked the wrong index for the per-board lookup. Migration
  `c5e1a7d39f24` runs it once as well.
