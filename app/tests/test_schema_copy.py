"""T-028: the schema is built once per test process; every test gets its own copy of it, without disk syncs."""
from sqlalchemy import create_engine, inspect, text

import database


def columns(connection) -> dict:
    found = inspect(connection)
    return {table: sorted(column["name"] for column in found.get_columns(table)) for table in found.get_table_names()}


def test_t_028_every_test_gets_a_copy_of_the_whole_schema(db_session, tmp_path):
    fresh = create_engine(f"sqlite:///{tmp_path / 'fresh.db'}")
    database.Base.metadata.create_all(fresh)
    with fresh.connect() as built, db_session.get_bind().connect() as copied:
        assert columns(copied) == columns(built)
    fresh.dispose()


def test_t_028_what_a_test_writes_stays_in_its_copy(db_session, schema_file):
    db_session.execute(text("CREATE TABLE written_by_a_test (x INTEGER)"))
    db_session.commit()
    template = create_engine(f"sqlite:///{schema_file}")
    assert "written_by_a_test" not in inspect(template).get_table_names()
    template.dispose()


def test_t_028_a_test_database_does_not_wait_for_the_disk(db_session, tmp_path):
    on_disk = create_engine(f"sqlite:///{tmp_path / 'file.db'}")
    for bind in (db_session.get_bind(), on_disk):
        with bind.connect() as connection:
            assert connection.execute(text("PRAGMA synchronous")).scalar() == 0  # OFF
    on_disk.dispose()
