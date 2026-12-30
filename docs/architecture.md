# CivicSense AI — Intelligent Civic Issue Reporting and Infrastructure Analytics for India

## Decision 002 — India-first adaptation, planned

This decision supersedes earlier dataset priorities. Retain React/TypeScript, FastAPI and PostgreSQL as a modular monolith. Use a configured city profile for Kolkata, West Bengal and KMC. Keep names and category translations separate from stable identifiers.

- Model state or union territory → city → municipal authority → versioned ward. Associate localities independently because boundaries change. Allow unknown wards, boroughs where applicable, and manual correction. Historical polygons cannot determine dispatch.
- Validate PIN codes as six ASCII digits with a nonzero first digit. Store as text. A PIN can span wards. Check GPS ranges and local jurisdiction separately using approved current geometry. Handle missing coordinates. Store UTC instants and display Asia/Kolkata (IST). Preserve source time zones on imports.
- Accept Unicode English, বাংলা, हिन्दी and mixed Roman Hindi/English (Hinglish). Preserve the original alongside optional language/script tags and normalized search copies. A citizen can override suggestions. Extend via translation catalogues. Prioritize accessible labels, keyboard navigation, screen readers, high contrast, low-bandwidth forms and a location alternative to maps.
- Start with manual issue selection for potholes, road cracks, garbage accumulation, illegal dumping, waterlogging, drainage/sewer, water supply, streetlights and other. Allow optional validated images and strip metadata before private storage. Minimize exact locations, restrict access by ownership and reviewer jurisdiction, review faces and plates, set retention limits and require consent before training.
- Track submission, review and updates using internal IDs. Display independent demo status prominently. City dashboard counts use minimum group sizes, coarse time and place, and separate reported issues from confirmed work. No dispatch or government status implied.
- Record training geography, boundary version, language, licence, evaluation slices and supported categories with model versions. Disable predictions outside validated scope. Separate international benchmarks from Indian evaluation and monitoring. Retain model comparisons, explainability, MLOps, security tests and deployment milestones.

## Architecture decision 001 — Student MVP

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
