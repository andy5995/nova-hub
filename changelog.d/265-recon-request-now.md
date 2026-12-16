### Added
- **Send a recon request now** (#265). BRE and FE league pages have a
  `Send now` button beside Recon Request (admins only). The hub's game asks
  every board for a Recon Update straight away, whether or not the timed
  request is on, and the timer keeps its own schedule. API:
  `POST /management/api/v1/leagues/{id}/recon-request`.
