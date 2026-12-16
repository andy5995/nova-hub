### Added
- **IB: mark the hub's board as a relay** (#243). A new per-league setting,
  off by default, writes the hub's roster line as `1 RELAY`. Players then see
  the hub's board only in Travel Times, not as an empty planet in the planet
  list, scores or diplomacy. The league stays a mesh. Turning it on needs the
  hub's game on IB 0.3.0 or later (RELAY came with protocol 8, so every board
  that can read the roster knows it). Changing it rewrites the roster, which
  the hub's game broadcasts on its next run. On the league page, IB leagues
  show "Hub's Board" in place of "Hub Routes Mail", which IB's roster never
  used.
