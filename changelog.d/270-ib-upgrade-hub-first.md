### Changed
- **IB League Coordinator: a protocol update now goes hub first** (#270). While
  the league is frozen, the panel lists the steps in order: update the hub's
  game, then each board, then thaw. It shows the hub's own game version and
  protocol. A board updated before the hub is marked `ahead of hub`, with the
  new version its held packets state, and a board still on an older version
  than the hub's game is marked `to update`.
- **"Quiet since" reads `no report yet`** instead of "not yet", which read as
  "not yet updated".
