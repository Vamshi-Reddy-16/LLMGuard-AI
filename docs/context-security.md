# Context security

Context records preserve source category, source reference, tenant, agent,
content hash and inspection status. Raw content is omitted by default. The
inspection pipeline treats retrieved passages and tool outputs as untrusted,
runs the existing injection detector and DLP layer, and quarantines suspicious
or privacy-sensitive material. A quarantined record is a recommendation for
review, not proof of malicious intent.
