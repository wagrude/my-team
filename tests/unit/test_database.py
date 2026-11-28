import sqlite3

import pytest

from myteam.database.connection import get_connection
from myteam.database.schema import initialize_database


def test_database_initialization_creates_tables(tmp_path):
    database_path = tmp_path / "test.db"

    with get_connection(database_path) as connection:
        initialize_database(connection)

        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert {"projects", "agents", "tasks"}.issubset(tables)


def test_task_requires_existing_project(tmp_path):
    with get_connection(tmp_path / "test.db") as connection:
        initialize_database(connection)

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "INSERT INTO tasks (project_id, title) VALUES (?, ?)",
                (999, "Invalid task"),
            )


def test_task_can_be_created_for_project(tmp_path):
    with get_connection(tmp_path / "test.db") as connection:
        initialize_database(connection)

        cursor = connection.execute(
            "INSERT INTO projects (name) VALUES (?)",
            ("MyTeam",),
        )
        project_id = cursor.lastrowid

        connection.execute(
            "INSERT INTO tasks (project_id, title) VALUES (?, ?)",
            (project_id, "Build backend"),
        )

        task = connection.execute(
            "SELECT title, status FROM tasks WHERE project_id = ?",
            (project_id,),
        ).fetchone()

        assert task["title"] == "Build backend"
        assert task["status"] == "pending"
