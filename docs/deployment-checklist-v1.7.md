# v1.7 deployment readiness checklist

- [x] Offline backend and frontend workflows preserved.
- [x] Application version set to `1.7.0`.
- [x] Deployment capability matrix recorded.
- [x] PostgreSQL/Redis service-backed CI definitions added.
- [x] Docker topology uses loopback host bindings and non-root images.
- [x] Terraform defaults disable compute and public ingress.
- [x] Backup and read-only verification workflow added.
- [x] AWS cost assumptions and cleanup checklist documented.
- [ ] PostgreSQL application repositories migrated and service-tested end to end.
- [ ] Redis broker-backed API jobs and worker recovery verified.
- [ ] Docker image build and Compose runtime verified.
- [ ] Browser E2E workflow green with screenshots captured.
- [ ] AWS plan reviewed and explicitly authorized.
- [ ] HTTPS, secrets, managed backups and budget alerts configured.

The unchecked items are intentional release limitations, not silently passing
features. No public deployment is claimed.
