# Policy lifecycle

Policy versions are stored per local project. A draft must pass the existing strict schema validator before creation. Publishing changes a draft to an immutable published version; editing requires creating a new version. The simulator evaluates controlled assessment fixtures against a selected version and returns `mutated_live_policy: false`.

Policy versions are provenance metadata for local development. They do not authorize tools or override application permissions. Threshold selection should use a validation set; the independent benchmark remains held out.
