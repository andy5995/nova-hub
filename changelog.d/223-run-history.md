### Changed
- **Old processing runs are kept as daily counts** (#223). A run older than the
  new `[processing] run_history_days` (default 90) is counted into
  `processing_run_days` and then deleted.
  - There is one row per day for the hub and one per league the run worked on.
  - The Processing page says how many runs in its window are counted by day only.
  - The league page's run count includes them.
  - Movement items outlive their run, unlinked.
  - Packets forget the run.
  - A run that a game reset points at is kept.
- **Generated-file rows go once retention has dropped their bodies** (#223),
  at `retention_days`. Until now the row stayed for good, saying only a name
  and a size: about 950 more a day.
- **A processing run records which leagues it worked on** (#223), in
  `processing_run_leagues`. A sysop's view of runs, the runs list's league
  column and the league page's count used to read this from the run's packets
  and file rows, which retention now deletes first. Migration `d8a2f4b61c37`
  fills it in for past runs from those same packets and file rows.
- On a copy of prod's database, the migration takes 2 s, and the first pass
  rolls up 13,918 runs and deletes 205,792 file rows in 14 s. A VACUUM
  afterwards takes the file to 166 MB, down from 198 MB with #222 alone.
