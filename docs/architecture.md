# Architecture decision 001 — Student MVP

Approved direction, implemented only as a foundation in M1. The original specification describes the long-term goals.

```mermaid
flowchart LR
    Browser[React and TypeScript] -->|HTTP JSON and uploads| API[FastAPI]
    API --> Cases[Complaint and access rules]
    Cases --> DB[(PostgreSQL)]
    Cases --> Files[Private image storage]
    Cases --> Inference[Local model inference]
    Training[Offline Python training] -->|Reviewed model version| Inference
```

## Why one backend?

A single student can trace a request from the form to a database record with one debugger. Routes handle HTTP, services enforce ownership and status transitions, and model functions return suggestions. These are Python modules in one process. React is the browser client. PostgreSQL keeps relationships and status history consistent.

## First workflow

1. Authenticate a resident and validate text, chosen category and optional upload. Restrict size and formats, decode safely and strip metadata. Keep files private and store references in PostgreSQL.
2. Save the complaint before attempting a lightweight prediction. Keep the chosen category separate from the model suggestion, version and reviewer correction.
3. If inference fails or a category is unsupported, preserve manual review. Check ownership and reviewer permissions on every read and update.
4. Display status history. This student demonstration has no municipal integration.

## Learning and scale

Start with public subsets and versioned experiment notes. NYC 311 is a candidate for closure time and spatial analysis. Agency closure does not prove repair. Verify actual resident text before classification. RDD2022 is a candidate for road images. Verify terms and split related examples together. Keep uploads out of training by default.

Train offline on CPU first. Use free Colab for heavier approved public data workloads. Load only trusted, evaluated models. Use simple local logs without personal data. Consider a queue only if slow inference or unreliable retries affect users, PostGIS when spatial queries justify it, and dedicated monitoring when local reports become insufficient. Measure before adding infrastructure.

Development and test are the only configured environments. Before public deployment, review secrets, HTTPS, access controls, rate limits, private storage, backups, and hosting costs. No paid services without approval.
