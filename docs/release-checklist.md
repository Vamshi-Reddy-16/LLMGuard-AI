# v1.1.0 release checklist

## Verified

- [x] Installable package and root SDK import: `from sdk import LLMGuardClient`
- [x] Clean-environment installation and test reproduction
- [x] Backend regression suite: 37 passing tests
- [x] Frontend production build
- [x] Offline CLI training and analysis
- [x] Pinned local ProtectAI DeBERTa CPU inference
- [x] 3,211-row independent benchmark report with provenance and corrected baselines
- [x] Credential scan and clean Git worktree before release changes
- [x] GitHub Actions packaging fix: `verify#26` passed for commit `9b7b747`

## Not verified in this environment

- [ ] Browser interaction and screenshots: Playwright CLI exists, but no Chromium binary is installed.
- [ ] Docker build/startup: Docker is not installed.
- [ ] Gemini live request: no authorized `GEMINI_API_KEY` is configured.
- [ ] MPS transformer execution: attempted and failed with the documented placeholder-storage error; CPU is the validated path.

## Release boundary

This is a local-first research and portfolio release, not a security certification. The detector does not authorize actions, guarantee prompt-injection prevention, or replace application isolation, identity, tool permissions, retention controls or human review.
