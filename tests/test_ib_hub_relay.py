"""The per-league setting that writes the hub's IB roster line as "1 RELAY" (#243)."""
import pytest
from fastapi.testclient import TestClient

from backend.models.database import GameImage, League, LeagueGame


@pytest.fixture
def db_session():
    """One connection for every thread: the API runs in TestClient's thread."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from backend.models.database import Base

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture
def api(db_session, monkeypatch):
    from main import app, management_app
    from backend.api.management import leagues as leagues_api
    from backend.core.database import get_db
    from backend.core.security import get_current_user
    from backend.models.database import SysopUser

    regenerated = []
    monkeypatch.setattr(leagues_api, "_regenerate_nodelist",
                        lambda db, league: regenerated.append(league.full_id))
    admin = SysopUser(username="admin", hashed_password="x", is_superuser=True)
    db_session.add(admin)
    db_session.commit()
    saved = {a: dict(a.dependency_overrides) for a in (app, management_app)}
    for a in (app, management_app):
        a.dependency_overrides[get_db] = lambda: db_session
        a.dependency_overrides[get_current_user] = lambda: admin
    client = TestClient(app, base_url="https://testserver")
    client.regenerated = regenerated
    yield client
    for a in (app, management_app):
        a.dependency_overrides.clear()
        a.dependency_overrides.update(saved[a])


def league(db, game="I", version=None, number="902"):
    lg = League(league_id=number, game_type=game, name=f"{number}{game}", is_active=False)
    db.add(lg)
    db.flush()
    image = None
    if version is not None:
        image = GameImage(game_type=game, version=version, dirname=f"ib-{version}-{number}",
                          manifest_sha256="0" * 64)
        db.add(image)
        db.flush()
    db.add(LeagueGame(league_id=lg.id, folder=f"{game}{number}",
                      image_id=image.id if image else None))
    db.commit()
    return lg


def put(api, lg, on):
    return api.put(f"/management/api/v1/leagues/{lg.id}", json={"ib_hub_relay": on})


def test_off_by_default(api, db_session):
    lg = league(db_session, version="v0.3.0")
    assert api.get(f"/management/api/v1/leagues/{lg.id}").json()["ib_hub_relay"] is False


def test_on_with_the_hub_on_0_3_0_rewrites_the_roster(api, db_session):
    lg = league(db_session, version="v0.3.0")
    r = put(api, lg, True)
    assert r.status_code == 200, r.text
    assert r.json()["ib_hub_relay"] is True
    assert api.regenerated == ["902I"]
    # Unchanged: no new roster.
    assert put(api, lg, True).status_code == 200 and api.regenerated == ["902I"]
    assert put(api, lg, False).json()["ib_hub_relay"] is False
    assert api.regenerated == ["902I", "902I"]


@pytest.mark.parametrize("version", ["v0.2.9", "0.3.0-rc1", None])
def test_refused_until_the_hubs_game_knows_relay(api, db_session, version):
    lg = league(db_session, version=version)
    r = put(api, lg, True)
    assert r.status_code == 400
    assert "0.3.0" in r.json()["detail"]
    # Turning it off is always allowed.
    assert put(api, lg, False).status_code == 200


def test_ib_only(api, db_session):
    assert put(api, league(db_session, game="B", version="1"), True).status_code == 400
