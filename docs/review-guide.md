# CivicSense engineering walkthrough

## Five-minute demonstration

Use the [local guide](local-platform.md), a disposable synthetic account and a non-identifying test illustration. Keep the private reviewer closed during screen sharing. Never project a mailbox, one-time code, address, cookie, MFA seed or real location.

1. Select Bengali, Hindi or English. Choose a synthetic photograph. Cover an area and review the flattened JPEG. Also show a text-only submission. Use a fictional locality without GPS.
2. Open the private report. Copy the editable draft or open the print dialog. Disable browser headers and footers to avoid exporting the private page URL. The original download creates a raster PDF. The print view retains DOM text, with actual PDF shaping and selection dependent on browser and font support.
3. Use the [KMC procedure](https://www.kmcgov.in/KMCPortal/jsp/ComplaintProcedure.jsp) and [search](https://www.kmcgov.in/KMCPortal/jsp/ComplaintSearch.jsp) as links only. Never submit demo data. A user-entered reference is unverified. A platform status or later photo cannot prove municipal action or independent repair.
4. In a separate synthetic staff session, compare wording, dates and evidence. A reviewer can reject the suggestion, create a link with a reason or undo it. Point out suppressed counts instead of inventing a map.
5. Show the aggregate readiness decision only. Explain why there is no trained prediction. End the session, remove downloaded demo files and check offline navigation.

## Architecture

```mermaid
flowchart LR
  PWA[React citizen and admin routes] -->|same origin| API[FastAPI]
  API -->|restricted role| DB[(PostgreSQL)]
  API --> Retrieval[Request-local word overlap]
  DB -->|suppressed cells| Grid[Admin grid groups]
  Journal[(Private review journal)] --> Gate[Read-only snapshot checks]
  Gate -. approval required .-> Eval[Offline experiment]
```

```mermaid
erDiagram
  accounts ||--o{ sessions : opens
  accounts ||--o{ complaints : owns
  complaints ||--o{ status_history : records
  complaints ||--o{ observations : receives
  complaints ||--o| photos : includes
  complaints ||--o| review_links : source
  complaints ||--o{ review_links : target
  accounts ||--o{ review_links : reviews
  accounts |o--o{ audit_events : acts
  complaints |o--o{ audit_events : concerns
```

## Interview discussion

- **Why rank candidates first?** A 30-day window plus matching city, municipality, category and locality or ward narrows the search. At most 50 recent descriptions become overlapping three-character features. TF-IDF downweights common fragments. Cosine compares direction, reducing the effect of length. Return ten results with stable ties. This is lexical matching within scripts. It cannot reliably bridge translations, handle negation or identify true duplicates. Test with independent pair judgments and recall at ten before expanding.
- **Why group cells?** Only Kolkata cells with five distinct accounts enter the algorithm. DBSCAN uses edge adjacency and three cells including the centre. Singletons and pairs remain ungrouped. Labels can change and indicate adjacent activity, not danger, recurrence or a verified defect. Repeated accounts, linked reports and population density can bias counts. Compare fixed months manually and document field evidence before prioritizing.
- **Why avoid an accuracy claim?** Four reviewed positives cannot characterize road diversity. No reviewed validation outcomes mean recall cannot be measured. See the [experiment card](vision/experiment.md).
- **Why no automatic retries on writes?** A lost response may follow a successful commit. Check the idempotency key and read back the report before retrying. Storage diagnostics must exclude connection URLs and request data.
- **Exercise.** Change one synthetic report from the same wording to unrelated text. Explain how a correct locality filter can still return a weak suggestion. Compare five records from one account with five independent accounts.
