### Fixed
- **A BRE or FE reset no longer hangs on "league-wide reset?"** (#201). dosemu
  sometimes swallows the key that answers it, as it does a lone ESC, and RESET
  then waited until the job gave up and restored the game ("the game didn't
  exit after the league-wide question"). The hub now presses again until the
  game says it has been reset, up to six times. New-league setup and image
  trials answer the same question the same way.
