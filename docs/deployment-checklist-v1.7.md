# v1.7 deployment readiness checklist

- [x] Offline backend and frontend workflows preserved.
- [x] Application version set to `1.7.0`.
- [x] Deployment capability matrix recorded.
- [x] PostgreSQL/Redis service-backed CI definitions added.
- [x] Docker topology uses loopback host bindings and non-root images.
- [x] Terraform defaults disable compute and public ingress.
- [x] Backup and read-only verification workflow added.
- [x] AWS cost assumptions and cleanup checklist documented.
- [ ] PostgreSQL application repositories migrated; disposable PostgreSQL transaction fixtures passed in CI.
- [ ] Redis metadata broker/rate-limit fixtures passed; API job integration and worker recovery remain open.
- [x] Backend and frontend container image builds passed in GitHub Actions; Compose runtime remains unverified.
- [x] Local Playwright smoke tests passed with Chromium 134 and sanitized screenshots were captured.
- [ ] AWS plan reviewed and explicitly authorized.
- [ ] HTTPS, secrets, managed backups and budget alerts configured.

The unchecked items are intentional release limitations, not silently passing
features. No public deployment is claimed.

Final release verification is recorded on the pushed v1.7 release head after
local tests, service-backed CI and browser smoke evidence were reviewed.
