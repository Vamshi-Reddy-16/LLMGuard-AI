# Human approval

Side-effect tools produce a deterministic `REQUIRE_APPROVAL` result. The
approval record is tenant-scoped, expires, stores a sanitized summary and binds
the requesting agent and canonical argument hash. Reviewers need the existing
`review:decide` permission. Consumption is a conditional database update, so a
single approval cannot be replayed successfully; changed arguments do not
match the approved hash.
