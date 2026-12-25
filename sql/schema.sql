CREATE TABLE repositories (
    repository_id    BIGINT PRIMARY KEY,
    owner            TEXT NOT NULL,
    name             TEXT NOT NULL,
    primary_language TEXT,
    created_at       TIMESTAMPTZ NOT NULL,
    UNIQUE (owner, name)
);

CREATE TABLE contributors (
    contributor_id BIGINT PRIMARY KEY,
    login          TEXT NOT NULL,
    account_type   TEXT NOT NULL
);

CREATE TABLE pull_requests (
    pr_id          TEXT PRIMARY KEY,
    repository_id  BIGINT NOT NULL REFERENCES repositories (repository_id),
    contributor_id BIGINT REFERENCES contributors (contributor_id),
    merged_by_id   BIGINT REFERENCES contributors (contributor_id),
    number         INTEGER NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL,
    closed_at      TIMESTAMPTZ,
    merged_at      TIMESTAMPTZ,
    UNIQUE (repository_id, number),
    UNIQUE (pr_id, repository_id, contributor_id),
    CHECK (closed_at >= created_at),
    CHECK (merged_at IS NULL OR closed_at IS NOT NULL)
);

CREATE TABLE cohort (
    contributor_id   BIGINT NOT NULL REFERENCES contributors (contributor_id),
    repository_id    BIGINT NOT NULL REFERENCES repositories (repository_id),
    first_pr_id      TEXT NOT NULL,
    episode_outcome  TEXT NOT NULL CHECK (episode_outcome IN ('merged', 'closed', 'open')),
    had_resubmission BOOLEAN NOT NULL,
    early_return     BOOLEAN NOT NULL,
    returned         BOOLEAN,
    PRIMARY KEY (contributor_id, repository_id),
    FOREIGN KEY (first_pr_id, repository_id, contributor_id)
        REFERENCES pull_requests (pr_id, repository_id, contributor_id),
    CHECK (early_return = (returned IS NULL))
);