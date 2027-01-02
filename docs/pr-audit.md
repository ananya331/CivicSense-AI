# Pull request evidence | 2 January 2027

Assisted engineering assessment. This inventory supplements the earlier reviews. No new human sign-off. All four PRs were opened by ananya331. Check live head IDs and required checks before any disposition.

| PR | Evidence and risk | Recommended disposition |
| --- | --- | --- |
| [1](https://github.com/ananya331/CivicSense-AI/pull/1) merged 158f82f | 35 files. Browser login and account persistence. Check backend/browser.py and backend/factors.py against current session tests. The development mailbox cannot prove production delivery. Shared image pins needed follow-up in #4. | Historical comment pending permission. No retrospective approval. |
| [2](https://github.com/ananya331/CivicSense-AI/pull/2) b4e70ed | 71 files. The earlier review found inconsistent complaint creation and evidence-insensitive retries. Browser and fixture paths were separated. Check backend/evidence.py and tests/test_browser_auth.py for changed, removed and added photos. Review mobile focus, private cache isolation and retry semantics again on this head. | Ajay requested changes at cb19457. Fresh review needed. |
| [3](https://github.com/ananya331/CivicSense-AI/pull/3) draft | b5ef615 failed the dependency gate. The subsequent integration includes #4. backend/review.py rechecks eligibility but ranks a bounded set of 50 recent candidates. Similarity cannot guarantee recall. backend/advice.py is disabled by default. Enforce human correction, avoid logging drafts and review aggregate differencing. | Keep draft pending current CI and independent review. |
| [4](https://github.com/ananya331/CivicSense-AI/pull/4) 3344727 | Both environments move to Pillow 13.1.0. tests/test_image_dependency.py checks alignment. 86 Windows tests and pip check passed. No migration. Audit returned no direct match. [Advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) needs upstream confirmation. | Comment pending evidence and Ajay's authorization. |

Cross-cutting checks include the 120-test integrated database suites and disposable migration round trip. Those runs do not establish per-head CI coverage, screen-reader behavior, production authorization or complete historical review. Verify the exact revision with gh pr diff NUMBER and gh pr checks NUMBER. Do not copy private evidence or exploit details into a public comment.
