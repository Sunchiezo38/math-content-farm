STATUS: REVIEW READY
BASELINE_SHA: b3157ec5568fd4948b5e20eb7e90ff77025c4948
BRANCH: feat/content-farm-v1
HEAD_SHA: 63b1b26e02753f211e7ee8778673b7d9b57628d5
TESTS: 149 passed

STRUCTURED_PROVIDERS_AUDITED: 6
STRUCTURED_PROVIDERS_ENABLED: OEIS

MATH_RECORDS: 20
STRUCTURED_CLAIMS: 76
SAFE_PARSED: 1
EXACT_VERIFIED: 0
KNOWN_REDISCOVERIES: 0
NOVEL_STRUCTURED_EXACT_VERIFIED: 0

HOOKLAB_READY: 0
HOOK_PREVIEWS: 0
FULL_RENDER_READY: 0
PRODUCTION_PILOTS: 0

OEIS: ENABLED bounded public JSON pilot
DLMF: SKIP policy/verifier mismatch
WIKIDATA: OPTIONAL metadata only
MEDIAWIKI_STRUCTURED: OPTIONAL supplemental only

WEB_V18_CLAIM_LIKE_RATE: 1/47
STRUCTURED_V19_CLAIM_LIKE_RATE: 100% provider-labelled fields
WEB_V18_EXACT_RATE: 0
STRUCTURED_V19_EXACT_RATE: 0/76

GROUNDING_QA: PASS
MATH_QA: PASS; term matching is not proof
SECURITY_QA: PASS
SECRET_SCAN: PASS
LINEAGE_HEAD_MATCH: PASS at generation head 63b1b26e02753f211e7ee8778673b7d9b57628d5

HOOK_REVIEW: media/STRUCTURED_CLAIM_LIVE_HOOKS.jpg
REPORT_ZIP: reports/reportv1.9.zip
GIT_PUSH: PENDING
MAIN_MERGED: NO

1. Random web harvesting stalled because formula spans lacked canonical claim fields and context.
2. The audit enables a small OEIS lane; DLMF is not bulk-retrieved.
3. Provider decisions are recorded in architecture/source_provider_decisions.md.
4. MathRecord preserves a provider-owned structured record.
5. Claims originate only in explicit formula/recurrence fields.
6. Exact verification was rerun; closed forms without a recurrence theorem remain NEEDS_NORMALIZATION.
7. Benchmark matching remains separate from novel metrics.
8. The comparison artifact shows high claim-field signal but the current verifier gap.
9. No unverified claim reached Content Director or Hook Lab.
10. The main remaining gaps are recurrence-to-closed-form symbolic proof and visual scene compilation.
11. Next stage: add a rigorously scoped recurrence verifier, then rerun this same replayable corpus.
