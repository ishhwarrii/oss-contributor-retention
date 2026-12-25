```mermaid

erDiagram

&#x20;   repositories ||--o{ pull\_requests : has

&#x20;   repositories ||--o{ issues : has

&#x20;   repositories ||--o{ cohort : has

&#x20;   contributors |o--o{ pull\_requests : "writes or merges"

&#x20;   contributors |o--o{ issues : opens

&#x20;   contributors |o--o{ reviews : submits

&#x20;   contributors |o--o{ comments : writes

&#x20;   contributors ||--o{ cohort : joins

&#x20;   pull\_requests ||--o{ reviews : receives

&#x20;   pull\_requests ||--o{ comments : receives

&#x20;   pull\_requests ||--o{ pull\_request\_issues : links

&#x20;   issues ||--o{ pull\_request\_issues : links

&#x20;   issues ||--o{ issue\_labels : has

&#x20;   pull\_requests ||--o| cohort : "is first PR"

```

