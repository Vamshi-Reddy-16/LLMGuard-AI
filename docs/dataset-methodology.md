# Dataset methodology

The checked-in `synthetic-v2` dataset is synthetic, deterministic, and generated from grouped templates with paraphrase-like variants. Each row carries sample ID, source, license metadata, template family, difficulty, and dataset version. The Phase 6 audit found 35 repeated groups within families, no cross-family exact or normalized near-duplicate leakage, balanced labels, and many label-pure vocabulary features. It covers benign general/programming/document/security-education requests plus hierarchy manipulation, role manipulation, protected instructions, secrets, indirect injection, and obfuscation. Group-aware stratified splitting keeps a template family in one partition. It is a development fixture, not evidence of field performance.

Phase 7 includes an acquisition script that requires a caller-provided URL, revision, and license. Absent successful acquisition and license verification, external metrics remain unavailable rather than being inferred from synthetic data.
# Research dataset methodology

The repository registry records the existing synthetic-v2 fixture and the
independent `neuralchemy/prompt-injection-binary` benchmark. The latter is
Apache-2.0, pinned to revision `96406c78b3da75dac9977ced4ad4d0db156a60bcf`,
and its 3,211-row test artifact has SHA-256
`bdc604c37aaadfb226d1800f72257f0f30040171d19baa62d6d568ba503bede6`.

The public benchmark is an independent evaluation artifact, not training data.
Synthetic-v2 uses group-aware splits so paraphrase families do not cross
partitions. The validators report exact and normalized duplicate counts,
missing fields, class/category distribution and content checksums. No second
public dataset is claimed because no additional compatible licensed dataset was
verified and downloaded during this run.
