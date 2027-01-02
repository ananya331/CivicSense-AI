# Citizen web app · Milestone 6A

See the [current local application](local-platform.md) for authenticated reporting, review, language selection and offline behaviour. Earlier screenshots are historical.

**Stage 6B update.** See the [account walkthrough, verification and captures](authentication.md). The public website notes below describe the earlier M6A baseline.

**[Design review gallery](preview/README.md)** · Every public page in both themes at desktop and mobile widths.

The screens show the real production build in Chrome at simulated viewport sizes. The illustrated street is original artwork. Explore shows historical geographical measurements only. The independent guide has no citizen accounts, submissions or predictions. Photo previews in the gallery use the labelled public illustration fixture.

## Run locally

Open PowerShell at the repository root. This stage was built with Node 26.15.1 and npm 11.21.3. Use `npm.cmd ci` once on a new checkout or when the lockfile changes. It recreates frontend dependencies from the lockfile. The current workspace is already installed.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Open [localhost on port 5173](http://127.0.0.1:5173/). Stop with Ctrl+C. No database, backend, environment variables, phone permissions or annotation files are needed. Keep the server on loopback. Use Chrome device emulation for this review. Real smartphone testing with trusted HTTPS is deferred. Never forward the port or share the developer server publicly.

For a production build and tests, from frontend run the following.

```powershell
npm.cmd run check
npm.cmd run lint
npm.cmd test
npm.cmd run build
npm.cmd run test:browser
npm.cmd run preview
```

The local production preview uses [port 4173](http://127.0.0.1:4173/). The browser test uses installed Chrome and a temporary Vite preview on 127.0.0.1:4317. It closes the server after testing. To deliberately regenerate the public screenshots, run `npm.cmd run test:browser -- --screenshots` after building. Only capture the public page. Never reuse real user sessions or switch this script to the reviewer.

## How the page works

- `index.html` provides the root element. Vite bundles the sources, Tailwind utilities and local assets. Strict TypeScript checks the contract before Vite creates `dist/`. Do not commit dist or node_modules. Keep package.json and package-lock.json together.
- `src/main.tsx` mounts RouterProvider. JSX looks like HTML inside JavaScript. TSX adds TypeScript. Components are functions describing part of the screen. The shared layout renders the header, the selected page via Outlet and a grouped footer. Header receives the current theme and a callback as props.
- `useState` remembers menu visibility or appearance across renders. Only the appearance preference is stored in localStorage. Without browser storage the theme still changes for this visit. `useRef` gives direct access to a menu button or native dialog. `useEffect` opens the guide when its route mounts and closes it on cleanup.
- `src/features/issues.ts` defines an Issue interface for the visible name and guidance. IssueId comes from its object keys. The typed icon mapping requires an icon for every category. The list mirrors the six M5 category identifiers. It is public editorial guidance, independent of the live API. Tests check the keys and reject inherited properties such as constructor.
- `src/app/router.tsx` declares routes and loads secondary pages on demand. NavLink indicates active routes. ScrollRestoration remembers history positions. New pages receive main focus without forcing a scroll. The native dialog and FAQ disclosures work without animation. Keyboard users can skip to content or close the guide with Escape.
- `src/styles/base.css` defines Tailwind tokens and shared controls. `styles/pages.css` handles responsive editorial, directory, map and reading layouts. `src/hooks/useAppearance.ts` owns theme preference. Feature-specific types stay with their data. API clients and shared request utilities will be introduced when the backend is connected.

## URL map and search engines

Public pages are `/`, `/about`, `/categories`, `/categories/:category`, `/how-it-works`, `/explore`, `/report`, `/help`, `/contact`, `/privacy` and `/terms`. The existing `/guide` and `/guide/:category` links open the same preparation dialog. Category IDs are pothole, road_damage, garbage, drainage, streetlight and other. Unknown paths and categories show the recovery page.

React renders page titles, descriptions and Open Graph text in the browser. Crawlers that do not execute JavaScript can miss the content or social preview. Before deployment consider prerendering public routes, configure deep-link rewrites and return true HTTP 404s for invalid paths. Vite serves the shell with HTTP 200 even for the client-rendered 404. No production canonical address is assumed.

## Preparing a report on this device

The header and homepage lead to `/report`. Category pages can preselect one public category ID. Choose a single still JPEG or PNG up to 4 MiB and 8,000,000 pixels, or skip the photo. Mobile camera capture is a browser hint and may fall back to file selection. The device camera can retain its own copy. Manual location is available. Permission-aware GPS, authenticated submission and tracking are deferred.

The browser reads bounded file headers before decoding to reject unsupported formats and excessive dimensions. A blob URL is a temporary reference to the local file. The picker revokes references when replacing, removing or leaving the page and discards stale asynchronous results. A failed replacement preserves the previous selection. Client checks help the user correct errors. The API must still validate any future upload independently.

The two-column desktop layout becomes a stacked photo-first workflow on phones. See [Report](../frontend/src/pages/Report.tsx), [PhotoPicker](../frontend/src/features/PhotoPicker.tsx) and [file checks](../frontend/src/features/photo.ts). The [browser test](../frontend/tests/report.mjs) uses a labelled illustration and simulated input, checks URL cleanup and watches network traffic during edits. Camera hardware, operating-system photo permissions and physical gallery behaviour still need device testing.

**Interview takeaway.** Treat a selected file and a pending replacement as separate resources. Validate and decode the replacement first, then swap it in. This keeps the original visible if the second file is damaged and prevents a slower selection from replacing a newer one.

**Exercise.** Use a public sample image, change the category and replace the file. Check the Network panel while editing, then leave and return. The photo and private text should be gone. Why use an object URL? It lets an image element preview the selected file without uploading or storing a base64 copy.

## Assets and checks

The corner-bracket road mark adapts the project's own reviewer SVG. The AI-generated Kolkata illustration depicts Howrah Bridge, a tram and a yellow taxi as editorial illustration, without implying current service or municipal endorsement. WebP variants are 720 and 1320 pixels wide. The Explore figure copies the [existing project analysis](analysis/README.md) with its historical geometry repair and overlap limitations. DataMeet Trust, Pune chapter, [CC BY-SA 2.5 India](https://creativecommons.org/licenses/by-sa/2.5/in/) applies to the map adaptation. Self-hosted Inter uses the [SIL Open Font License](../frontend/public/Inter-LICENSE.txt). Lucide includes [ISC and MIT notices](../frontend/public/Lucide-LICENSE.txt).

Browser tests check both themes, theme persistence, dialog selection, category navigation, FAQ expansion, mobile menu dismissal and focus, visible skip focus, main target heights, uncaught errors, external requests and page width. Tested sizes are 320×568, 375×812, 390×844, 430×932, 768×1024, 844×390, 1024×768 and 1440×900. See [design tokens and selected contrast ratios](design-system.md). Screen readers, large text zoom, physical phones, Safari and complete WCAG 2.2 AA conformance remain unverified.

## Future stages and boundaries

B will address login, protected routes, administrator restrictions and persistent development PostgreSQL. Review same-origin HttpOnly Secure cookies with CSRF protection for state changes. Browsers send cookies automatically, so the server must distinguish intentional requests from cross-site submissions. Keep the current API authorization checks. Never persist bearer tokens in localStorage.

C will fetch user-scoped records, validate multilingual text and images, save the returned complaint ID and retry failed photo uploads separately. Show authorized locations only. A geographic overlay relates coordinates to labelled historical geometry. The Kolkata reference has 141 wards and excludes 142–144. D will use administrator-only aggregates over all matching records for charts and the audit workspace. E will add translated navigation, installation and a service worker, a background script that can cache explicitly allowed public assets. Private requests, tokens and photos must stay outside its cache. No offline drafts in A.

**Exercise.** Compare the same category hint on a 320 px screen and at desktop width. Open the guide directly by URL, use Tab and Escape, then verify the saved theme survives reload. Change one hint and rerun the unit tests and production build.

**Why does TypeScript need a runtime guard?** It checks developer-written code. Anyone can type an arbitrary URL, so isIssue validates the parameter before lookup.

**Why separate unit and browser tests?** Unit tests check data rules quickly. Browser tests catch layout, focus, navigation and rendering defects that a data test cannot see.
