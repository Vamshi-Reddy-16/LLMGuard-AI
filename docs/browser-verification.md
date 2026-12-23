# Browser verification

`frontend/e2e/smoke.spec.js` defines local Playwright smoke coverage for the
scanner shell and a 390px viewport. The dedicated workflow installs an official
Chromium binary in the ephemeral CI runner and starts the backend/frontend only
for the test job. It does not publish screenshots or deploy the application.

The current release workstation has no Chromium binary and no Playwright package,
so local browser interaction and screenshots remain unverified here. A green CI
run is the evidence required before describing browser QA as verified.
