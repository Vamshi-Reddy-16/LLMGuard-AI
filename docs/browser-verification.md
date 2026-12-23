# Browser verification

`frontend/e2e/smoke.spec.js` defines local Playwright smoke coverage for the
scanner shell and a 390px viewport. The dedicated workflow installs an official
Chromium binary in the ephemeral CI runner and starts the backend/frontend only
for the test job. It does not publish screenshots or deploy the application.

The official Chromium 134 build was acquired in the user cache and both smoke
tests passed locally. The resulting sanitized screenshots are
`docs/screenshots/phase17-dashboard.png` and `docs/screenshots/phase17-scanner.png`.
Full authenticated workflow coverage and a green CI browser run remain separate
release evidence.
