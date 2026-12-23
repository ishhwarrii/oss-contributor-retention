import os
import sqlite3
import sys
from pathlib import Path

from dotenv import load_dotenv

from collector import collect, setup
from github_client import make_fetch


def main():
    load_dotenv()
    if len(sys.argv) != 2 or "/" not in sys.argv[1]:
        sys.exit("Usage: python src/run.py owner/name")

    token = os.getenv("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is missing from .env")

    owner, name = sys.argv[1].split("/", 1)
    Path("data").mkdir(exist_ok=True)
    db = sqlite3.connect("data/github.db")
    setup(db)
    collect(db, make_fetch(token), owner, name)

    total = db.execute(
        "SELECT COUNT(*) FROM pull_requests WHERE repo = ?", (f"{owner}/{name}",)
    ).fetchone()[0]
    print(f"{total} pull requests stored for {owner}/{name}")


if __name__ == "__main__":
    main()
