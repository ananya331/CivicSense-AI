# CivicSense AI security policy

Development only. Public deployment is blocked. No public testing target is authorized.

## Reporting privately

Use GitHub's private vulnerability reporting on this repository if enabled. Otherwise contact a maintainer through an existing trusted private channel. If none is available, request a private contact without disclosing details. Maintainers must publish and test a monitored private reporting channel before launch.

Give the affected version, expected and observed behaviour, impact and minimal reproduction using synthetic records. Exclude credentials, raw logs, private locations, photographs and personal data. Never post sensitive reports in issues or pull requests. Stop on unexpected access and do not collect further evidence from another person's account.

Maintainers should acknowledge privately, assign a responder and follow the [incident procedure](docs/security/incident-response.md). Report exposed credentials immediately even if removed from the latest revision.

## Contributor workflow

Start with the [engineering requirements](docs/security/README.md). Review the [threat model](docs/security/threat-model.md), record evidence in the [risk register](docs/security/risk-register.md) and enforce the [deployment checklist](docs/security/deployment-checklist.md). A passing test suite alone cannot authorize release.
