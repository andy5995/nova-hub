### Changed
- **A release's frontend is built by CI, and `deploy.sh <tag>` fetches it**
  (#227). novahub-vtr's 458 MB ran out of memory type-checking the frontend
  during the v0.14.0 deploy.
  - A tag push runs `frontend-dist`. It builds and type-checks the frontend,
    then publishes it to gitea's package registry as
    `nova-hub-frontend/<tag>`, with a SHA-256 and the commit it was built from.
  - A pinned deploy downloads and checks that build before anything moves.
    It stops, having changed nothing, if the build is missing, fails its
    checksum or was built from another commit.
  - `NOVA_HUB_BUILD_FRONTEND=1` builds on the host instead. `--ref` and
    `--here` still build locally.

### Fixed
- **A failed frontend build no longer leaves the hub with no UI** (#227).
  `deploy.sh` deleted `dist` before building. Every mode now readies the new
  one beside the tree and swaps it in only once it is complete.
