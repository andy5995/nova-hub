### Added
- **IB: mark the hub's board as a relay** (#243). A new per-league setting
  writes the hub's roster line as `1 RELAY`. Players then see the hub's board
  only in Travel Times, not as an empty planet in the planet list, scores or
  diplomacy, and the hub's game takes no realms. The league stays a mesh. It
  is on for a new IB league; existing leagues start off. If the hub's board
  has realms, the league page names them and warns that a relay shuts them
  out. Changing the setting rewrites the roster, which the hub's game
  broadcasts on its next run. On the league page, IB leagues show "Hub's
  Board" in place of "Hub Routes Mail", which IB's roster never used.
