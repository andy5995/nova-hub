### Fixed
- **`deploy.sh` says which tool is missing** (#212). With no pnpm or uv found it
  exited 1 with no message; it now stops with `STOP: no pnpm on this host`.
- **`deploy.sh --here` no longer removes packages the lock lacks** (#215). On
  novahub-hl that took out the DataTruss telemetry wrapper the hub's unit
  starts from, so the next restart failed. Dev's venv is now synced without
  removing anything, and lists what is kept that `uv.lock` doesn't have.
