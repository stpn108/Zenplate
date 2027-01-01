"""
Pytest configuration and shared fixtures.
"""
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import sqlite3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set required env vars before imports (prevents crashes on module load)
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

import database
from tests.limits import check_app

# Register pytest-asyncio plugin
pytest_plugins = ['pytest_asyncio']


def pytest_sessionstart(session):
    """EC-001: no session runs on code with an unexplained cap (see limits.py)."""
    if hasattr(session.config, "workerinput"):  # pytest-xdist worker: already checked
        return
    found = check_app()
    if found:
        pytest.exit(
            "EC-001: numbers that cut data off without an explanation. Remove the cap, "
            "or explain it as described in .claude/error-classes.md:\n" + "\n".join(found),
            returncode=1,
        )


@event.listens_for(Engine, "connect")
def no_disk_syncs(dbapi_connection, connection_record):
    """T-028: a test database is thrown away after the test, so SQLite need not wait for the disk after each commit.
    Measured on a server in a derived project: 28 ms per commit with syncs, 0.03 ms without."""
    if isinstance(dbapi_connection, sqlite3.Connection):
        dbapi_connection.execute("PRAGMA synchronous=OFF")


@pytest.fixture(scope="session")
def schema_file(tmp_path_factory):
    """T-028: every table, built once per test process (once per xdist worker). Each test gets a copy: building the
    schema grows with every table and migration, copying the file stays well under a millisecond."""
    path = tmp_path_factory.mktemp("schema") / "schema.db"
    template = create_engine(f"sqlite:///{path}")
    database.Base.metadata.create_all(template)
    template.dispose()
    return path


@pytest.fixture
def db_session(schema_file):
    """Creates a temporary in-memory DB session with all tables."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    source = sqlite3.connect(schema_file)
    with test_engine.connect() as connection:
        source.backup(connection.connection.driver_connection)
    source.close()
    with Session(test_engine) as session:
        yield session
