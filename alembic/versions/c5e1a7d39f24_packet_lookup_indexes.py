"""packet lookup indexes

Three indexes on packets, for the queries that slowed prod to a crawl once
Immortal Barons had added ~450k rows (#186):

- ix_packets_league_filename_dest: (league_id, filename, dest_bbs_index), the
  one-row lookup behind every download and every file collect_outbound files.
- ix_packets_league_source: (league_id, source_bbs_index), a board's packets by
  sender, newest first; the league status page and member_watch.
- ix_packets_unprocessed: a partial index of the rows with processed_at NULL,
  which every processing run starts by fetching.

Prod was given ix_packets_unprocessed by hand on 2026-12-06 to end the
incident, under this name and definition, so each is created only if missing.

Then ANALYZE, bounded, so the planner has statistics from the start; the hub
refreshes them daily (backend/core/database.py: refresh_planner_stats).

Revision ID: c5e1a7d39f24
Revises: a7c3e9d15b42
Create Date: 2026-12-06 21:30:00.000000

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "c5e1a7d39f24"
down_revision = "a7c3e9d15b42"
branch_labels = None
depends_on = None


def _indexes() -> set:
    return {i["name"] for i in sa.inspect(op.get_bind()).get_indexes("packets")}


def upgrade() -> None:
    have = _indexes()
    if "ix_packets_league_filename_dest" not in have:
        op.create_index("ix_packets_league_filename_dest", "packets",
                        ["league_id", "filename", "dest_bbs_index"])
    if "ix_packets_league_source" not in have:
        op.create_index("ix_packets_league_source", "packets",
                        ["league_id", "source_bbs_index"])
    if "ix_packets_unprocessed" not in have:
        op.create_index("ix_packets_unprocessed", "packets", ["id"],
                        sqlite_where=sa.text("processed_at IS NULL"))
    if op.get_bind().dialect.name == "sqlite":
        op.execute("PRAGMA analysis_limit=1000")
        op.execute("ANALYZE")


def downgrade() -> None:
    have = _indexes()
    if "ix_packets_unprocessed" in have:
        op.drop_index("ix_packets_unprocessed", table_name="packets")
    if "ix_packets_league_source" in have:
        op.drop_index("ix_packets_league_source", table_name="packets")
    if "ix_packets_league_filename_dest" in have:
        op.drop_index("ix_packets_league_filename_dest", table_name="packets")
