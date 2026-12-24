import sqlite3

import pytest

from collector import collect, setup
from github_client import make_fetch

ROWS = "SELECT id, author_type FROM pull_requests ORDER BY id"


def new_db():
    db = sqlite3.connect(":memory:")
    setup(db)
    return db


def fake_github(pages, crash_on=None):
    state = {"crash_on": crash_on}

    def fetch(query, variables):
        number = int(variables["cursor"] or 0)
        if number + 1 == state["crash_on"]:
            state["crash_on"] = None
            raise ConnectionError

        bot = {"__typename": "Bot", "id": "b", "databaseId": 1}
        nodes = [
            {"id": f"{number}-{i}", "createdAt": "2025-01-01T00:00:00Z",
             "closedAt": None, "mergedAt": None, "author": author,
             "number": number * 2 + i, "mergedBy": None}
            for i, author in enumerate([None, bot])
        ] if pages else []
        page_info = {
            "hasNextPage": number + 1 < pages,
            "endCursor": str(number + 1) if pages else None,
        }
        return {"data": {
            "rateLimit": {"remaining": 5000, "resetAt": "2030-01-01T00:00:00Z"},
            "repository": {"pullRequests": {"pageInfo": page_info, "nodes": nodes}},
        }}

    return fetch


def test_rerun_after_crash_matches_clean_run():
    clean, crashed = new_db(), new_db()
    collect(clean, fake_github(50), "o", "n")

    fetch = fake_github(50, crash_on=37)
    with pytest.raises(ConnectionError):
        collect(crashed, fetch, "o", "n")
    collect(crashed, fetch, "o", "n")

    assert crashed.execute(ROWS).fetchall() == clean.execute(ROWS).fetchall()


def test_errors_do_not_move_the_cursor():
    db = new_db()
    with pytest.raises(RuntimeError):
        collect(db, lambda query, variables: {"errors": ["bad"]}, "o", "n")
    assert db.execute("SELECT * FROM progress").fetchall() == []


def test_null_and_bot_authors_are_stored():
    db = new_db()
    collect(db, fake_github(1), "o", "n")
    assert db.execute(ROWS).fetchall() == [("0-0", None), ("0-1", "Bot")]


def test_empty_repository_finishes():
    db = new_db()
    collect(db, fake_github(0), "o", "n")
    assert db.execute("SELECT done FROM progress").fetchone() == (1,)


def test_client_honours_retry_after():
    class Response:
        def __init__(self, status, headers):
            self.status_code = status
            self.headers = headers

        def json(self):
            return {"data": {}}

    responses = iter([Response(429, {"retry-after": "7"}), Response(200, {})])
    waits = []
    fetch = make_fetch("token", send=lambda *a, **k: next(responses), sleep=waits.append)

    assert fetch("query", {}) == {"data": {}}
    assert waits == [7]


def test_number_and_merger_are_stored():
    db = new_db()
    result = fake_github(1)("query", {"cursor": None})
    nodes = result["data"]["repository"]["pullRequests"]["nodes"]
    nodes[1]["mergedBy"] = {"databaseId": 42}

    collect(db, lambda query, variables: result, "o", "n")

    rows = db.execute(
        "SELECT number, merged_by_db_id FROM pull_requests ORDER BY number"
    ).fetchall()
    assert rows == [(0, None), (1, 42)]
