# CivicSense AI — Intelligent Civic Issue Reporting and Infrastructure Analytics for India

## Decision 009 · Local advisory and deletion boundaries

The authenticated form checks whether a local suggestion provider is configured. Without one, text and images remain in the draft until submission. With an approved local provider, an explicit button sends only the description, UI language and optional image. The server validates and sanitizes the image. A null result, invalid output or failure leaves category choice manual. The selection remains editable and submission does not call inference. No prediction is currently deployed. See [API contracts](backend.md).

Repeated reporting areas count qualifying months for each category and coarse Kolkata cell after excluding confirmed duplicate sources. Each month requires five distinct accounts. The ten most persistent combinations are review leads, not a diagnosis or an emergency queue. The server uses the same region, city, municipality, date, locality or ward and category criteria when listing and confirming candidates.

The [operator erasure transaction](security/local-operations.md) runs outside the application with a separate local account. Web runtime grants remain unchanged. The test harness exercises authenticated traffic only inside a disposable database and reports timing without payloads.

## Decision 008 · Keep recommendations reviewable

The [walkthrough and ER diagram](review-guide.md) describe the current flows. Rank only within the authenticated administrator query. Keep vectors in memory and avoid storing scores. Cluster only already suppressed cells, with no access to raw location inputs in the grouping function. Trend publication requires five distinct accounts per category and month. The [road pipeline](vision/experiment.md) is isolated from platform accounts and uploads.

## Decision 007 · Citizen reports and independent administration

The local modular monolith now implements the [citizen, review and PWA workflows](local-platform.md). The Vite allowlist covers auth, reports, complaints and admin. PostgreSQL migrations 0003 and 0004 add observations, review links, activity timestamps, MFA session proof and replay counters. Existing complaints, users and media remain intact. Keep 0003 and 0004 downgrades confined to disposable tests because they destroy new records.

POST /reports carries a bounded JSON payload with optional base64 JPEG or PNG. Base64 costs about a third extra in transit. The server checks size, decodes and sanitizes before committing report, first event and image together. The browser reuses the same random UUID on retry. A per-owner row lock serializes writes. The local browser intake limits each user to 100 reports and 20 updates per case. The older API routes remain available for compatibility. Production needs one quota across all routes.

GET and POST /complaints/{id}/observations separate citizen evidence from status history. Owner or admin reads require an authorized parent and observation. POST /admin/matches/{id} creates a reviewed directional link and /undo removes it. Source reports have at most one primary. Neither operation merges ownership. POST /admin/summary aggregates the entire platform independently from list pagination. CSV downloads record export audit events. Private assets use no-store and the worker caches only public reconnection guidance.


## Decision 006 · Browser identity

[Stage 6B](authentication.md) supersedes the M5 bearer and M6A reserved identity routes below. React calls a same-origin development proxy. FastAPI owns verification, session rotation, CSRF checks and role decisions. PostgreSQL stores credential hashes and expiring digests. A local development mailbox is separate from both Git and the private reviewer. Only interim role views are enabled.

## Decision 005 — Public React entry point (M6A)

The public layout wraps dedicated pages with shared navigation, appearance controls, footer and browser history. Public categories have details under /categories/:category. Keep the guide separate from citizen submission. The complete public map is in the [frontend guide](frontend.md).

### Reserved paths, excluded from public navigation

| Experience | Paths | Access and layout |
|---|---|---|
| Identity (B) | `/login`, `/register` | Public sign-in and citizen registration. Introduce Login in the header only when available. |
| Citizen (C) | `/dashboard`, `/complaints`, `/complaints/:id`, `/my-map`, `/profile`, `/settings` | Protected mobile navigation for dashboard, reporting, history and profile. Show only the citizen’s own locations. Extend the existing public `/report` draft with authorized submission only after sign-in is implemented. |
| Administrator (D) | `/admin`, `/admin/complaints`, `/admin/complaints/:id`, `/admin/analytics`, `/admin/map`, `/admin/audit` | Role-gated management sidebar and compact phone navigation. Validate privileges on every backend request. |

Keep the API namespace separate from browser routes when implementing the same-origin proxy. Reserve client code under src/api for that integration. Add shared request types and utilities when they have real consumers.

The [Stage A application](frontend.md) uses Vite, strict TypeScript, React Router and Tailwind. It serves local public assets and routes only. The separate reporting guide accepts a category ID only. The public `/report` route uses temporary browser state and local file decoding. Do not put descriptions, locations or images in route parameters, persistent storage, analytics or caches. Future inference can consume a validated File after consent, but a suggestion must remain distinct from the user’s confirmed category. Its only persistent browser preference is appearance. Account support, API calls, persistent development database setup, maps, analytics, translations and installation are gated later stages. Keep the reviewer on its independent port and never proxy it through the citizen application.

## Decision 004 — Independent citizen backend, implemented in M5

One local Uvicorn process runs the FastAPI factory. Pydantic checks data at the HTTP boundary. SQLAlchemy binds values in queries. Psycopg connects to a small PostgreSQL pool. Alembic manages versioned schema changes. The [operator guide](backend.md) describes the contracts, security boundaries and exercise.

```mermaid
erDiagram
    ACCOUNTS ||--o{ SESSIONS : authenticates
    ACCOUNTS ||--o{ COMPLAINTS : owns
    COMPLAINTS ||--|{ STATUS_HISTORY : records
    ACCOUNTS ||--o{ STATUS_HISTORY : changes
    COMPLAINTS ||--o| PHOTOS : includes
    ACCOUNTS o|--o{ AUDIT_EVENTS : acts
    COMPLAINTS o|--o{ AUDIT_EVENTS : concerns
```

The private reviewer keeps its own Tornado server, credentials, photographs and SQLite database. There is no citizen API access to those files or queues. The API uses loopback bearer sessions in M5. Evaluate same-origin HTTPS, secure cookies and CSRF controls before connecting the PWA. The design below describes future browser behaviour.

Each report stores the location as submitted. A location snapshot preserves historical wording and permits missing ward data. It is not a validated gazetteer. Add versioned jurisdiction references only with authoritative coverage. No automatic city routing. Store one sanitized JPEG in a separate row for this small local volume. Move to dedicated private object storage only if measured database growth, backups or retrieval cost justify it.

The optional interfaces in backend/ai.py describe multilingual category suggestions, pothole, road and garbage detections, model limitations, explanations, duration estimates and geographic clustering. Only intake fields enter a suggestion. Never supply final status or closure timestamps at prediction time. Score calibration, consent, validation, versioned persistence and fallbacks require later approval. No model is loaded or called.

## Decision 003 — Mobile-first citizen PWA (planned)

Kolkata is the first demonstration city. Keep two trust boundaries. The [private reviewer](vision/mobile.md) runs locally with SQLite and has no citizen accounts or offline cache. The future citizen application has no route to that database or dataset.

1. Start with a one-column phone workflow and expand to tablet and desktop layouts. React renders components, TypeScript checks their data shapes, Vite builds the assets and Tailwind CSS handles responsive styling. Use labelled controls, keyboard focus, touch targets, scalable text, high contrast and screen-reader announcements. Test portrait, landscape and slow connections. Provide English, Hindi and Bengali navigation, Unicode complaint text and Hinglish input with manual language/category selection when recognition is uncertain.
2. One HTTPS FastAPI modular monolith exposes REST resources such as POST /complaints and GET /complaints/{case_id}. Use secure registration, login, protected profiles, expiring HttpOnly Secure sessions, CSRF checks, per-record ownership and administrative roles. Store users, reports and status history in PostgreSQL with migrations. Add PostGIS for spatial queries when useful. Validate image size and actual content, strip metadata, keep files private and authorize every read. Never train on uploads without consent.
3. Offer gallery upload, an optional camera capture action and an explicit location button. Browser permissions let the user grant or refuse device access. Always allow text-only submission and manual address or map pin. Preview and compress images when appropriate, defer maps and charts, paginate history and retry safely with submission IDs. Support manual ward entry including 142–144. Label historical DataMeet boundaries and retain attribution. Provide accessible lists alongside interactive maps.
4. Suggestions for potholes, other road damage, garbage and complaint category must allow correction and manual submission even on timeout. Keep classification, regression, clustering, multilingual NLP, CNNs, transfer learning, detection, explainability, evaluation and MLOps monitoring in scope. Show citizen history, independent status tracking and dashboards. Give admins review tools and responsive aggregate infrastructure charts with small-count privacy safeguards. Never imply government delivery without an authorized integration.
5. A Progressive Web App is a website enhanced for installation and intermittent connectivity. A web app manifest describes the name, start URL, standalone display and icons (192 and 512 px, maskable variant and Apple touch icon). Serve over HTTPS. A service worker runs separately from the page and may cache only versioned public shell assets and an offline help page. Keep authenticated pages, API calls, map queries, photos, tokens and personal records out of caches and browser storage. Offline draft support starts with optional language and generic category only, expiring within a day and cleared on logout. Keep sensitive fields in memory, warn before closing and require online confirmation. Never silently queue submissions. Prompt before activating updates, protect unfinished work and retire obsolete caches.
6. Android Chrome can offer installation through a browser prompt or menu. On iPhone document Safari Share → Add to Home Screen. Always support ordinary tabs without installation. Detect capabilities, request notifications only on user action and offer an in-app inbox. iOS/iPadOS Web Push requires a Home Screen web app on supported versions (16.4+). Keep push text generic. Verify install, offline isolation, logout, updates, denied permissions and AI outage on real devices before release. See [MDN installation](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) and [WebKit mobile push](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/).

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

1. Authenticate a resident and validate text, chosen category and optional upload. Restrict size and formats, decode safely and strip metadata. Keep files private and use a separate PostgreSQL photo row for the local MVP.
2. Save the complaint before attempting a lightweight prediction. Keep the chosen category separate from the model suggestion, version and reviewer correction.
3. If inference fails or a category is unsupported, preserve manual review. Check ownership and reviewer permissions on every read and update.
4. Display status history. This student demonstration has no municipal integration.

## Learning and scale

Start with public subsets and versioned experiment notes. NYC 311 is a candidate for closure time and spatial analysis. Agency closure does not prove repair. Verify actual resident text before classification. RDD2022 is a candidate for road images. Verify terms and split related examples together. Keep uploads out of training by default.

Train offline on CPU first. Use free Colab for heavier approved public data workloads. Load only trusted, evaluated models. Use simple local logs without personal data. Consider a queue only if slow inference or unreliable retries affect users, PostGIS when spatial queries justify it, and dedicated monitoring when local reports become insufficient. Measure before adding infrastructure.

Development and test are the only configured environments. Before public deployment, review secrets, HTTPS, access controls, rate limits, private storage, backups, and hosting costs. No paid services without approval.
