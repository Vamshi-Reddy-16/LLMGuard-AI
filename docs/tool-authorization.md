# Tool authorization firewall

Tool calls pass through identity, tenant, scope, registration, enabled-status
and strict argument checks. Unknown tools and missing scopes are denied. High
risk or side-effect tools return `REQUIRE_APPROVAL`; they are never executed by
the firewall. Registered handlers are explicit Python callables owned by the
application and are not dynamically imported. No `eval`, `exec`, subprocess or
arbitrary plugin execution is permitted.

`POST /api/v1/tools/authorize` requires an active agent credential with the
`tool:request` scope. The returned argument hash binds any later execution to
the exact approved arguments. Model findings may be included as advisory
evidence but cannot change the authorization result.
