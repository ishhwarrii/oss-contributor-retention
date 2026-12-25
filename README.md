# What Makes Open-Source Contributors Come Back?

An observational study of whether first-time pull request authors return to a repository.

**Status:** protocol, pull request collector and database schema are complete. Next: choosing the study repositories. There are no results yet.

## Research questions

1. Is a faster maintainer response associated with higher retention?
2. Is the outcome of the first contribution associated with retention?
3. Are beginner-friendly labels associated with retention?
4. Is the quality of maintainer feedback associated with retention?
5. Is time to merge associated with retention?
6. Are repository size and activity associated with retention?
7. Which factors best predict a returning contributor?

## Method in brief

- Unit of analysis: one contributor in one repository.
- Cohort: first pull requests opened from January 2024 to June 2025.
- Exposures are measured up to day 7 after the first pull request.
- Retention means a new contribution within 180 days after day 7.

The full protocol is in [METHODOLOGY.md](METHODOLOGY.md).

## Setup

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add a read-only GitHub token to `.env`, then run:

```powershell
python -m pytest
python src/run.py owner/name
```

Data is saved to `data/github.db`. If a run stops, the same command resumes it.

## Project structure

```
src/collector.py       pages through pull requests and saves them
src/github_client.py   sends requests and handles rate limits
src/run.py             command line entry point
tests/                 tests that run without network access
```

## Limitations

- Results will show associations, not causes.
- Only public GitHub activity is visible.
- The collector stores pull request summaries only, not reviews or comments yet.
- Runs resume where they stopped and do not refresh pages already saved.

## Data and privacy

Raw data is not committed. Published results will be aggregated, without usernames or comment text.

## License
This project is licensed under the [MIT License](LICENSE).
