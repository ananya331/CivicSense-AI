# CivicSense AI design system

The teal corner brackets frame a white road and lane divider. Together they represent inspection of urban infrastructure. Keep the original inline SVG beside the CivicSense wordmark with AI in teal on navy. Use a 32 px mark and 8 px clear space. Avoid seals or official insignia. Give headings the task name and put local context, such as India and the dataset, above it.

## Tokens

The working reference is [app.css](../ml/review_assets/app.css). Reuse these semantic roles in future Tailwind theme definitions. Follow the OS theme. Avoid remote fonts, icon requests and third-party analytics in the private reviewer.

| Role | Light | Dark |
|---|---|---|
| Page / paper | #F1F5F9 / #FFFFFF | #0A1120 / #152136 |
| Text / secondary | #0F172A / #475569 | #F8FAFC / #BCCCDC |
| Accent / selected | #07685F / #E2F6F1 | #5EEAD4 / #103D41 |
| Control edge / focus | #778599 / #2563EB | #8295AE / #93C5FD |
| Error | #B91C1C | #FCA5A5 |
| Primary action | White on #07685F | White on #07685F |

Use navy #0F172A on amber #F59E0B for warnings with explicit text. Reserve orange #FF8C1A and cyan #00EFFF for D40 and other source boxes. Draw a dark keyline behind each stroke and print the class code. Never encode decisions with colour alone.

Calculated contrast on paper is 17.85 and 15.41 to one for main text, 7.58 and 9.83 for secondary text in light and dark respectively. White on the primary action measures 6.66 to one. These checks cover specific pairs only.

## Type and layout

- Prefer installed Inter, Segoe UI, Noto Sans Devanagari and Noto Sans Bengali with system fallbacks. Set body and inputs at 16 px, controls at 14–15 px, question at 21 px, page title at 20–32 px. Allow Indic scripts to wrap without clipping. Reserve letter spacing for short Latin metadata.
- Work from 4 px increments, normally 8 px within control groups and 16–24 px between sections. Use 6 px corners on controls and 10 px on frames. Use thin separators on flat surfaces. Reserve the floating shadow for status feedback and popovers.
- Use native controls and small local stroke SVGs with consistent line weights, accessible names and visible text for ambiguous actions. Avoid decorative motion, gradients, badge clusters, card grids and emoji navigation.
- Start stacked. Compact at 540 px and below. Portrait tablets retain the wide image above decisions. At 900 px use a sticky image beside the form, capped at 1320 px overall. Short landscape screens from 680 px can split earlier. The toolbar occupies its own row so it never masks pixels.

## Component contracts

Implement only components used by the active feature. Share behaviour first and extract reusable components when repeated. The private reviewer uses native HTML, CSS classes and small JS handlers. The following contracts also govern future React components.

| Family | Behaviour |
|---|---|
| Buttons, inputs, selects, search and filters | Persistent labels, keyboard operation, field errors and reset. Keep user input after validation. |
| Header, sidebar and mobile bottom navigation | Shared destinations, current location, logical tab order and safe-area padding. Restrict administration on the server. |
| Dialogs, confirmations and tooltips | Confirm discard, allow cancel and restore focus. Provide hints on focus and touch. Never hide required information in hover text. |
| Toasts, status, errors and empty states | Announce success only after acknowledgement. Give errors a recovery action. Distinguish zero results, unavailable data and loading. |
| Tables and pagination | Headers, sort state, current page and accessible next/previous controls. Preserve filters. Prioritize essential columns on phones. |
| Charts and maps | Label dates, units, source, uncertainty and coverage. Resize to container. Provide a list or data table with equivalent information. |
| Image viewers and uploads | Keep original aspect ratio, use shared transforms for overlays, allow reset and non-gesture controls. Show upload progress, size limits, cancellation and retry. |
| Loading skeletons | Reserve final layout size for slow loads, hide decoration from screen readers, announce status and avoid flashing. Prefer plain loading text for quick actions. |

For every interactive component define default, hover where supported, visible keyboard focus, active, selected where applicable, disabled, busy and error behaviour. Keep status messages readable without animation. See [acceptance checks](ui-ux-guidelines.md).
