# Session security

Sessions expire after 12 hours, are revocable server-side and are revoked after password changes. Logout revokes the current session. Session tokens and CSRF tokens are generated with `secrets`, hashed before persistence and never written to audit events. HTTPS, secure cookie configuration, reverse-proxy hardening, rate limiting and account recovery controls remain deployment requirements.
