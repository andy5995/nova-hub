### Changed
- **FastAPI 0.165 and Starlette 1.10** (#187, Renovate #182). The API specs in
  `docs/` gain the `ctx` and `input` fields of a validation error.

### Security
- **A link the hub builds no longer depends on Starlette to refuse a malformed
  `Host` header** (#187). Starlette 1.x replaces such a header with the
  server's own address, so a claim, re-link or sign-in link would have carried
  `127.0.0.1:8000`; the hub now reads the header as sent and answers 400.
- **The check that every Management API route needs a session or is listed as
  public sees the routes again** (#187). FastAPI 0.165 holds included routers
  as one entry, so the check found no routes and passed on nothing; it now
  walks them as served and fails if it finds fewer than 80.
