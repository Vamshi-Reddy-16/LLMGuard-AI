# Release sprint progress

## LLMGuard-AI v2.0.0

- Preserved the six pre-existing untracked duplicate report files.
- Added Compose release smoke coverage and CI workflow in `82e7de2`.
- Fixed fresh-checkout setup in `2cc5456`.
- Updated browser CI to use runner Chromium and the correct CORS origin in `993cc30` and `5b1c860`.
- Extended manuscript build timeout in `cfdb7ea`.
- Added the Redis runtime dependency required by the distributed worker image in `7f60308`.
- Made Compose’s frontend origin explicit in `c07d98e`.
- Local backend/frontend/fresh-install checks pass as previously recorded; Docker is unavailable locally.
- Stable release remains blocked until actual Compose and authenticated browser workflow runs are observed passing. No `v2.0.0` tag was created.

## GridCast-AI

- Initialized a separate local repository at `../GridCast-AI` (`6bfbf7f`).
- Verified a deterministic synthetic fixture with 2,160 hourly observations, data-quality checks, chronological feature construction, two regression baselines, FastAPI health/forecast smoke, four backend tests and a React production build.
- GitHub repository creation/publication is blocked because the available GitHub connector exposes repository/file operations but no repository-creation operation, and `Vamshi-Reddy-16/GridCast-AI` does not currently exist.

