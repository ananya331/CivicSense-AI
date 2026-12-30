# Product and UI engineering standards

Apply the [design system](design-system.md) to every new screen and change. Each control needs a working task, every metric a source. Avoid decorative charts, fictitious partnerships, testimonials and placeholder actions.

## Product journeys

**Private reviewer, implemented.** Inspect the unmarked image first, choose independently, compare boxes, explain disagreements and save. Keep the photograph and actions together. The progress disclosure shows real latest decisions per alias. A failed save must leave the decision recoverable where possible. Never silently replace a newer revision. Preserve Tkinter compatibility.

**Citizen PWA, planned.** A concise public landing page explains independent reporting and links to registration, sign-in and help. Home prioritizes Report an issue and tracking. Use short steps for description and category, optional camera or gallery preview, location by pin or manual entry, then confirmation. Allow edits without losing earlier steps. Keep history, status timeline, notifications, profile, language, settings and accessibility help reachable. Support English, Hindi, Bengali and Hinglish input. Denied permissions, an offline connection and unavailable AI each need a clear next action. Follow the [privacy and offline architecture](architecture.md).

**Administration, planned.** Use a separate role-checked workspace with a desktop sidebar and compact phone navigation. Start with a real complaint queue, search, date and category filters, severity definitions, ownership, status actions, human verification and audit history. Link ward maps to accessible tables. Show coverage, aggregation window and counts on infrastructure charts. Keep model evaluations separate from civic activity. Show evaluation split, model version and sample size. Display honest empty states when data is unavailable. Never infer missing ward boundaries or show individual private locations.

**AI results, planned.** Show the original upload, suggested category, optional boxes and separately toggled explanation heatmaps. Describe limitations and uncertainty. Label raw scores as model scores and document calibration before interpreting probabilities. Allow correction, rejection and manual submission after timeout or failure. Keep source annotations visibly distinct from predictions.

## Engineering review

- Separate presentation, state, API and persistence. Use strict TypeScript for the PWA, typed Python boundaries, versioned migrations and documented request, response and failure contracts. Validate at the server, check ownership and role on every protected operation and keep secrets outside code. Centralize environment settings and pin justified dependencies.
- Prefer small local assets. Load one review image at a time. Preserve decoded pixels for labels even when PNG costs more bandwidth. For the citizen app use preview compression, responsive image sizes, lazy maps, split routes, bounded queries and pagination. Cache public assets only. Measure changes on slow networks and affordable phones before release.
- Run lint, format, automated workflow and security checks. Report failures and limits. Keep documentation and meaningful commits scoped to the approved milestone. Never use real private reviews for UI tests.

## Visual acceptance checklist

1. Render the actual UI at 320, 375, 390, 430, 768, 1024 and 1440 px plus landscape. Inspect spacing, image aspect ratio, visible controls, alignment, wrapping and overflow. Check both themes, long Hindi and Bengali labels, text zoom and the software keyboard.
2. Aim for WCAG 2.2 AA. Check ordinary text at 4.5 to one, large text and meaningful control boundaries at 3 to one. Prefer 44 px touch targets. Test keyboard-only operation, visible focus, focus return, screen readers, reduced motion and equivalents for gestures. Record gaps before claiming compliance.
3. Exercise loading, empty, validation, expired sessions, network failure, retry, conflict, cancellation and success. Verify each navigation path. Check map and chart alternatives once implemented.
4. Use fixture-only captures. Record browser, viewport, data source and failures. Real Android Chrome, iPhone Safari, tablets and assistive technologies require separate verification. Simulation alone cannot establish support.

See the [private mobile guide](vision/mobile.md) for the local test procedure.
