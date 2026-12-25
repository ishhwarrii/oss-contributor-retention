```mermaid
erDiagram
    repositories ||--o{ pull_requests : has
    repositories ||--o{ issues : has
    repositories ||--o{ cohort : has
    contributors |o--o{ pull_requests : "writes or merges"
    contributors |o--o{ issues : opens
    contributors |o--o{ reviews : submits
    contributors |o--o{ comments : writes
    contributors ||--o{ cohort : joins
    pull_requests ||--o{ reviews : receives
    pull_requests ||--o{ comments : receives
    pull_requests ||--o{ pull_request_issues : links
    issues ||--o{ pull_request_issues : links
    issues ||--o{ issue_labels : has
    pull_requests ||--o| cohort : "is first PR"
```
