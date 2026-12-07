"""run history: the leagues a run worked on, and per-day rollups (#223)

- processing_run_leagues: which leagues each run worked on, so a run stays
  attributed after retention deletes the packets and file rows it was read
  from. Backfilled here from exactly those, the rule scope.runs_touching used.
- processing_run_days: the counts of runs that retention has rolled up.
- processing_run_items.processing_run_id becomes nullable: an item outlives
  its run once the run is rolled up.

Revision ID: d8a2f4b61c37
Revises: c5e1a7d39f24
Create Date: 2026-12-07 07:00:00.000000

"""
import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "d8a2f4b61c37"
down_revision = "c5e1a7d39f24"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "processing_run_leagues",
        sa.Column("processing_run_id", sa.Integer(),
                  sa.ForeignKey("processing_runs.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("league_id", sa.Integer(),
                  sa.ForeignKey("leagues.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_index("ix_processing_run_leagues_league_id", "processing_run_leagues",
                    ["league_id"])
    op.execute("""
        INSERT OR IGNORE INTO processing_run_leagues (processing_run_id, league_id)
        SELECT id, league_id FROM processing_runs WHERE league_id IS NOT NULL
        UNION SELECT DISTINCT processing_run_id, league_id FROM packets
              WHERE processing_run_id IS NOT NULL
        UNION SELECT DISTINCT processing_run_id, league_id FROM processing_run_files
              WHERE league_id IS NOT NULL
    """)

    op.create_table(
        "processing_run_days",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("league_id", sa.Integer(),
                  sa.ForeignKey("leagues.id", ondelete="CASCADE"), nullable=True),
        *(sa.Column(name, sa.Integer(), nullable=False) for name in (
            "runs", "completed", "failed", "problems", "packets_processed",
            "packets_failed", "packets_unconsumed", "packets_quarantined")),
    )
    op.create_index("ix_processing_run_days_day_league", "processing_run_days",
                    ["day", "league_id"])

    with op.batch_alter_table("processing_run_items") as batch_op:
        batch_op.alter_column("processing_run_id", existing_type=sa.Integer(), nullable=True)


def downgrade() -> None:
    op.execute("DELETE FROM processing_run_items WHERE processing_run_id IS NULL")
    with op.batch_alter_table("processing_run_items") as batch_op:
        batch_op.alter_column("processing_run_id", existing_type=sa.Integer(), nullable=False)
    op.drop_index("ix_processing_run_days_day_league", table_name="processing_run_days")
    op.drop_table("processing_run_days")
    op.drop_index("ix_processing_run_leagues_league_id", table_name="processing_run_leagues")
    op.drop_table("processing_run_leagues")
