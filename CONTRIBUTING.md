# Contributing to CivicSense AI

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
