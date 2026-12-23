# Five-minute interview demo

1. **0:00–0:30 — frame the problem.** Say that prompts, RAG passages and agent
   requests are untrusted, and detection is advisory.
2. **0:30–1:20 — prompt scanner.** Run `make demo`, open the local dashboard,
   analyze the benign fixture and the controlled suspicious fixture, and show
   evidence plus the policy recommendation.
3. **1:20–2:10 — RAG.** Open the RAG Security Lab and show provenance, retrieved
   passages and the reviewed context distinction.
4. **2:10–3:20 — agent security.** Register/select a synthetic agent, show an
   allowed read-only tool, a denied missing-scope request and an approval-bound
   operation. Explain that the model never grants permission.
5. **3:20–4:20 — research.** Open benchmark/model analytics and identify the
   3,211-row independent result as historical, not a guarantee.
6. **4:20–5:00 — engineering.** Show `make doctor`, the SDK example and the
   release-readiness page. State the PostgreSQL, Docker and cloud limitations.
