import sqlite3
import time
from datetime import datetime, timezone

QUERY = """
query($owner: String!, $name: String!, $cursor: String) {
  rateLimit { remaining resetAt }
  repository(owner: $owner, name: $name) {
    pullRequests(first: 100, after: $cursor,
                 orderBy: {field: CREATED_AT, direction: ASC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        id number createdAt closedAt mergedAt
        mergedBy {
          ... on User { databaseId }
          ... on Bot { databaseId }
        }
        author {
          __typename
          ... on User { id databaseId }
          ... on Bot { id databaseId }
        }
      }
    }
  }
}
"""


def setup(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS pull_requests (
        id TEXT PRIMARY KEY, repo TEXT NOT NULL,
        created_at TEXT, closed_at TEXT, merged_at TEXT,
        author_type TEXT, author_id TEXT, author_db_id INTEGER,
        fetched_at TEXT, number INTEGER, merged_by_db_id INTEGER);
    CREATE TABLE IF NOT EXISTS progress (
        repo TEXT PRIMARY KEY, end_cursor TEXT, done INTEGER NOT NULL);
    """)


def save_page(db, repo, prs):
    page = prs["pageInfo"]

    with db:
        for pr in prs["nodes"]:
            author = pr["author"] or {}
            merger = pr["mergedBy"] or {}
            db.execute(
                """INSERT INTO pull_requests
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?, ?)
                   ON CONFLICT(id) DO UPDATE SET
                       closed_at = excluded.closed_at,
                       merged_at = excluded.merged_at,
                       merged_by_db_id = excluded.merged_by_db_id,
                       fetched_at = excluded.fetched_at""",
                (pr["id"], repo, pr["createdAt"], pr["closedAt"], pr["mergedAt"],
                 author.get("__typename"), author.get("id"), author.get("databaseId"),
                 pr["number"], merger.get("databaseId")),
            )

        db.execute(
            """INSERT INTO progress VALUES (?, ?, ?)
               ON CONFLICT(repo) DO UPDATE SET
                   end_cursor = COALESCE(excluded.end_cursor, progress.end_cursor),
                   done = excluded.done""",
            (repo, page["endCursor"], not page["hasNextPage"]),
        )


def wait_for_reset(limit):
    reset = datetime.fromisoformat(limit["resetAt"].replace("Z", "+00:00"))
    seconds = (reset - datetime.now(timezone.utc)).total_seconds()
    time.sleep(max(seconds, 0) + 5)


def collect(db, fetch, owner, name):
    repo = f"{owner}/{name}"
    row = db.execute(
        "SELECT end_cursor, done FROM progress WHERE repo = ?", (repo,)
    ).fetchone()
    cursor, done = row if row else (None, False)

    while not done:
        result = fetch(QUERY, {"owner": owner, "name": name, "cursor": cursor})
        if result.get("errors"):
            raise RuntimeError(result["errors"])

        prs = result["data"]["repository"]["pullRequests"]
        save_page(db, repo, prs)

        cursor = prs["pageInfo"]["endCursor"]
        done = not prs["pageInfo"]["hasNextPage"]

        limit = result["data"]["rateLimit"]
        if not done and limit["remaining"] < 100:
            wait_for_reset(limit)
