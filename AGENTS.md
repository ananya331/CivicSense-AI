# CivicSense AI working agreement

Preserve active paired review. Never test writes against the real journal. Keep certificates and backups outside Git and synchronized storage. Verify a fresh isolated recovery before handover.

Apply CONTRIBUTING.md to every revision, including drafts and historical audits. Ananya reviews Ajay's work and Ajay reviews Ananya's. Require the reviewer's independent assessment and fresh explicit authorization for the exact revision, disposition and account. Verify CLI identity before GitHub writes, verify published evidence and restore Ananya's CLI identity. Only the owner can authorize a merge commit after checks and review. Maintain docs/HANDOFF.md and the editable study material. Never put private backup material in Git.

For every new or updated pull request follow the [review and merge workflow](CONTRIBUTING.md#review-and-merge-workflow). Require a genuine cross-contributor review of the current head and separate owner authorization to merge.

For every milestone read [SECURITY.md](SECURITY.md) and the [mandatory controls](docs/security/README.md) before changes. Identify affected data and trust boundaries, implement relevant controls with the feature, test denial and failure cases and update the [risk register](docs/security/risk-register.md) with actual evidence and limitations. Preserve independent branding, licences and attribution. Use individual accounts and reviewed changes. Never expose the laptop, reviewer or private databases. No unauthorized scans, paid services or significant installations. Block public release on missing gates or unresolved high or critical risk. Require explicit owner approval before deployment.

For every interface read and apply [the design system](docs/design-system.md) and [UI engineering and QA guidelines](docs/ui-ux-guidelines.md). Render the changed flow, inspect phone and desktop layouts, test real interactions and states, and report unverified accessibility and device coverage. Use only privacy-safe fixtures for screenshots.

Read PROJECT_SPEC.md, ROADMAP.md and docs/architecture.md before changes. Preserve the original specification and Git configuration. The approved student scope and explicit user instructions govern sequencing.

- Work on one approved milestone at a time. Explain prerequisites, purpose and plan before editing. Implement in small steps and explain key code and commands in beginner-friendly language.
- Run relevant tests, review changes and report real outcomes and limitations. Update documentation and the checklist. Give a small exercise, an interview takeaway and a suggested commit message. Stop for explicit approval before the next milestone.
- Run the local checks in README.md. Add dependencies only as required. Never push automatically.
- Software only. Use public datasets with verified terms and user uploads. No hardware, sensors, external camera setup or purchases. No paid services without explicit approval.
- Keep a modular monolith. Defer workers, brokers, microservices and dedicated monitoring until measurements justify them.
- Start small. Document provenance, label synthetic fixtures, prevent leakage and compare against baselines. Keep secrets, personal data, large datasets and model binaries out of Git. Never train on uploads without consent.
- Use free local resources first. Use free Colab for heavier training when appropriate. Verify deployment before claiming success.
