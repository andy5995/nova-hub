"""The plans SQLite picks for the hub's hottest packet queries (#186).

On 2026-12-06 prod spent most of its time waiting on the disk. Three queries had
plans that read rows by the hundred thousand:

- the one-row lookup by (league, filename, board), behind every download and
  every file collect_outbound files: SQLite, with no statistics, took the
  (league, dest) index and walked every packet that board had ever been sent;
- every processing run's "what is unprocessed?", which had no index at all and
  read the whole table;
- the league status page's "this board's newest packets", by sender, which no
  index covered.

These assert the plan, not the timing: a plan is the same on a 2,000-row test DB
as on prod's 478k rows, where the timing is not.
"""
import datetime as dt

import pytest
from sqlalchemy import text
from sqlalchemy.dialects import sqlite

from backend.core.database import refresh_planner_stats
from backend.models.database import League, Packet

BOARDS = ["01", "02", "04", "05", "06"]


@pytest.fixture
def ib_league(db_session):
    league = League(league_id="015", game_type="I", name="IB 015", is_active=True)
    db_session.add(league)
    db_session.commit()
    now = dt.datetime(2026, 12, 6)
    # A broadcast's shape: one file, a row per board, nearly all processed.
    db_session.execute(Packet.__table__.insert(), [
        {"filename": f"L015-2-{n:013d}-0.BRP", "league_id": league.id,
         "source_bbs_index": "02", "dest_bbs_index": board, "sequence_number": n,
         "file_size": 100, "uploaded_at": now,
         "processed_at": None if n >= 398 else now}
        for n in range(400) for board in BOARDS
    ])
    db_session.commit()
    return league


def _plan(db, query) -> str:
    sql = str(query.statement.compile(dialect=sqlite.dialect(),
                                      compile_kwargs={"literal_binds": True}))
    return " | ".join(r[3] for r in db.execute(text(f"EXPLAIN QUERY PLAN {sql}")))


def _one_row_lookup(db, league):
    """collect_outbound's per-board check; _download_packet's has the same filter."""
    return db.query(Packet.id).filter(
        Packet.league_id == league.id, Packet.filename == "L015-2-0000000000123-0.BRP",
        Packet.dest_bbs_index == "04")


class TestOneRowLookup:
    def test_without_statistics_it_does_not_walk_the_board(self, db_session, ib_league):
        """A fresh DB, or prod before #186: no sqlite_stat1."""
        plan = _plan(db_session, _one_row_lookup(db_session, ib_league))
        assert "ix_packets_league_filename_dest" in plan, plan

    def test_with_statistics_it_does_not_walk_the_board(self, db_session, ib_league):
        refresh_planner_stats(db_session)
        plan = _plan(db_session, _one_row_lookup(db_session, ib_league))
        assert "ix_packets_league_dest_downloaded" not in plan, plan
        assert "filename" in plan, plan


class TestUnprocessed:
    def test_a_processing_run_does_not_read_the_table(self, db_session, ib_league):
        query = db_session.query(Packet).filter(Packet.processed_at == None)  # noqa: E711
        plan = _plan(db_session, query)
        assert "ix_packets_unprocessed" in plan, plan
        assert len(query.all()) == 2 * len(BOARDS)


class TestBySender:
    def test_the_status_page_does_not_read_the_league(self, db_session, ib_league):
        """game_status._ib_view: the hub's newest packets, to any board."""
        query = (db_session.query(Packet)
                 .filter(Packet.league_id == ib_league.id, Packet.source_bbs_index == "01")
                 .order_by(Packet.id.desc()).limit(20))
        plan = _plan(db_session, query)
        assert "ix_packets_league_source" in plan, plan
        assert "TEMP B-TREE" not in plan, plan


class TestRefreshPlannerStats:
    def test_it_writes_statistics_for_packets(self, db_session, ib_league):
        refresh_planner_stats(db_session)
        rows = db_session.execute(text(
            "SELECT idx FROM sqlite_stat1 WHERE tbl = 'packets'")).scalars().all()
        assert "ix_packets_league_filename_dest" in rows

    def test_it_can_run_again(self, db_session, ib_league):
        refresh_planner_stats(db_session)
        refresh_planner_stats(db_session)
