# Contributing to CivicSense AI

Review changes to shared-source access and temporary device trust explicitly. Confirm private backups remain excluded. Verify predecessor heads and check deployment authorization separately from merge authorization.

## Review and merge workflow

For merged or closed requests, compare the original head and the current implementation. Record remaining defects in docs/pr-audit.md and link a regression-tested correction against main. Obtain fresh permission for any retrospective comment. Never backdate decisions or present assisted analysis as independent sign-off. Use COMMENT when evidence is insufficient, REQUEST_CHANGES for blockers and APPROVE only after all applicable gates and human acceptance.

Apply this process to each new PR and every subsequent push, including merges from a dependency.

| PR author | Independent reviewer |
| --- | --- |
| ananya331 | ajay-0602 |
| ajay-0602 | ananya331 |

1. Use GitHub CLI for authenticated operations on ananya331/CivicSense-AI. Record the author, base, head SHA, open reviews and mergeability. Verify the active login with `gh api user --jq .login`. Before commits and pushes verify repository-local author settings and effective author and committer. Use the contributor's own GitHub noreply address. Preserve global settings and editor sign-ins.
2. Inspect the entire diff against main and the implementation in context. Check functionality, security, privacy, architecture, performance, UI, accessibility, tests and maintainability. Inspect migrations, existing data, privileges and rollback. Verify Actions runs and required checks for that exact SHA. Report absent checks separately. Use synthetic fixtures for local testing and screenshots.
3. Present findings, test evidence, uncertainty and a recommended decision to the other contributor. Identify assisted analysis honestly. Keep sensitive details in an approved private channel. Require the reviewer's own independent assessment and explicit authorization for the account, PR, exact SHA and disposition. Never infer approval from account availability or a previous authorization.
4. With authorization, switch via `gh auth switch -h github.com -u REVIEWER`, verify the effective login and recheck the head. Stop on a mismatch. Use the GitHub CLI reviews API with explicit commit_id, event and body. Explain the decision with affected files, impact, corrections and verification. Read the resulting review back from GitHub and verify author, SHA, state and URL. Restore and verify ananya331 in a finally block even after a failure.
5. For REQUEST_CHANGES, correct the feature branch, add regression tests, rerun affected tests and security checks, inspect staged changes, commit and push under the authorized contributor. Update the same PR with results and request fresh review. Do not dismiss objections or reuse sign-off after a push.
6. Only Ananya authorizes a merge. Verify head-specific reviewer approval, resolved blockers, applicable checks and security gates, and no conflicts. Use a merge commit with an expected-head guard. Never bypass protections or force-push. Verify the merge SHA and synchronize dependent branches without rewriting history. Retest and request review again.

| GitHub event | Decision |
| --- | --- |
| APPROVE | Reviewer accepts the exact revision and all applicable requirements pass. |
| REQUEST_CHANGES | Blocking defects, security issues, failed checks or significant regressions remain. GitHub records CHANGES_REQUESTED. |
| COMMENT | Nonblocking observations or insufficient evidence for a decision, with no known blocker. |

These are contributor responsibilities. Repository settings and automated checks alone cannot establish human sign-off.

Start with the approved scope in [ROADMAP.md](ROADMAP.md), [working agreement](AGENTS.md), [design system](docs/design-system.md) and [UI checklist](docs/ui-ux-guidelines.md). Use a separate branch per change. Before branching, check for existing work and coordinate with its author.

```powershell
git status --short
git switch -c feature/public-help-search
```

## Coordinate the work

- For two contributors, one can own layouts, navigation, design tokens and route configuration while the other owns page content, feature logic and page-level checks. Agree on route names, component props and acceptance tests first. Assign one person to update shared configuration or the lockfile.
- Keep citizen development independent of the private reviewer. Do not use real reports, accounts, photographs or review decisions for testing. Never include secrets, local databases or personal information in issues, commits or screenshots.
- Preserve the distinction between working behaviour and research plans. Document data provenance, asset licences, accessibility and mobile limitations. Do not imply endorsement or government submission.

## Before a pull request

From the root run the [Windows checks](README.md#run-the-checks-on-windows). For frontend work follow [frontend verification](docs/frontend.md), including production build and real-browser checks. Include public desktop and mobile captures when changing the UI. Inspect the change with `git diff --check`, `git status --short` and `git diff`. Stage specific reviewed paths only. Inspect `git diff --cached` before committing.

Use a short scoped commit such as `feat(help): support filtering public questions`. Open a pull request against main when authorized. Describe purpose, affected routes, commands and results, limitations and rollback. Ask the other contributor to review keyboard use, small screens, data handling and regressions. Resolve conflicts together. Keep contributor identities and history intact. Merge only after review and milestone approval.
