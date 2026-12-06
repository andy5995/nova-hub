### Changed
- **`nova_hub_manage_node: false` hands Node.js and pnpm to the fleet**
  (lime/ansible#19), like `nova_hub_manage_caddy` and `nova_hub_manage_dosemu`.
  The fleet's nodesource role installs the same NodeSource 22 line and a
  pinned `/usr/bin/pnpm` on all three nova hosts. `frontend/package.json` now
  names `pnpm@10.28.0` as its `packageManager`, the version both pin.
