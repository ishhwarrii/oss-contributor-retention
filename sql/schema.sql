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
CREATE TABLE issues (
    issue_id      TEXT PRIMARY KEY,
    repository_id BIGINT NOT NULL REFERENCES repositories (repository_id),
    author_id     BIGINT REFERENCES contributors (contributor_id),
    number        INTEGER NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL,
    closed_at     TIMESTAMPTZ,
    UNIQUE (repository_id, number),
    CHECK (closed_at >= created_at)
);

CREATE TABLE issue_labels (
    issue_id   TEXT NOT NULL REFERENCES issues (issue_id),
    label_name TEXT NOT NULL,
    labeled_at TIMESTAMPTZ NOT NULL,
    removed_at TIMESTAMPTZ,
    PRIMARY KEY (issue_id, label_name, labeled_at),
    CHECK (removed_at >= labeled_at)
);

CREATE TABLE pull_request_issues (
    pr_id    TEXT NOT NULL REFERENCES pull_requests (pr_id),
    issue_id TEXT NOT NULL REFERENCES issues (issue_id),
    PRIMARY KEY (pr_id, issue_id)
);

CREATE TABLE reviews (
    review_id    TEXT PRIMARY KEY,
    pr_id        TEXT NOT NULL REFERENCES pull_requests (pr_id),
    reviewer_id  BIGINT REFERENCES contributors (contributor_id),
    state        TEXT NOT NULL
        CHECK (state IN ('APPROVED', 'CHANGES_REQUESTED', 'COMMENTED', 'DISMISSED')),
    submitted_at TIMESTAMPTZ NOT NULL,
    body         TEXT
);

CREATE TABLE comments (
    comment_id TEXT PRIMARY KEY,
    pr_id      TEXT NOT NULL REFERENCES pull_requests (pr_id),
    author_id  BIGINT REFERENCES contributors (contributor_id),
    kind       TEXT NOT NULL CHECK (kind IN ('conversation', 'inline')),
    created_at TIMESTAMPTZ NOT NULL,
    body       TEXT NOT NULL
);