### Fixed
- **A member's Immortal Barons broadcast no longer stays in `packets/outbound`
  for ever** (#210). Retention kept any file that an undelivered row named, and
  the hub's own row for a broadcast is never downloaded, because the hub's game
  takes its copy from inbound. So every file a member broadcast was kept.

### Changed
- **The hub deletes delivered Immortal Barons packet rows**, not just their
  files, after the new `[processing] packet_retention_days` (default 14)
  (#210).
  - An IB league writes a row per board for every broadcast; on prod that was
    451k of the 478k packet rows after 40 days.
  - A row still waiting for its board is kept however old, and so is any row
    that an attack or traffic sighting, a realm name or a game's settings point
    at.
  - IB packet files now age out on the same window instead of `retention_days`.
  - On a copy of prod's database, the first pass deletes 268k rows in 7 s. A
    VACUUM afterwards (`purge_retention.py --vacuum`) takes the file from
    412 MB to 198 MB.
