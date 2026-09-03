STATUS: REVIEW READY
BASELINE_SHA: ee9278e5d931c983d4eb61b3675a7465706d3ff3
BRANCH: feat/content-farm-v1
HEAD_SHA: 37e3cd6381a067bdd17366000fa487393ff7a1f8
TESTS: 122 passed

V14_PREFLIGHT: PASS
LIVE_MODE: PASS
REPLAY_MODE: PASS
LIVE_REPLAY_EQUIVALENCE: PASS

PROVIDERS_IMPLEMENTED: MediaWiki, Wikimedia Pageviews, Stack Exchange Mathematics, arXiv metadata, Crossref metadata
PROVIDERS_USED: crossref, mediawiki, stackexchange_math, wikimedia_pageviews
SOURCE_DOCUMENTS: 60
SOURCE_DOMAINS: doi.org, en.wikipedia.org, math.stackexchange.com
SOURCE_FAILURES: 19
LICENSE_QA: PASS

FACT_CANDIDATES: 60
GROUNDED_FACTS: 60
CONTRADICTIONS: 0
RESEARCH_PACKETS: 59

PHENOMENA: 59
PHENOMENA_REJECTED: 0
CATALOG_NOVELTY: PASS

CONCEPT_CANDIDATES: 177
HOOKLAB_READY: 0
FULL_RENDER_READY: 0
HOOK_PREVIEWS: 0
PRODUCTION_PILOTS: 0

GROUNDING_QA: PASS with verifier blocks preserved
MATH_QA: honest NEEDS_VERIFIER for live mathematical cores
CAPABILITY_ROUTER: PASS
DIVERSITY_QA: PASS
SECURITY_QA: PASS
SECRET_SCAN: PASS
LINEAGE_HEAD_MATCH: PASS for LIVE→REPLAY artifacts

HOOK_REVIEW_SHEET: media/LIVE_IDEA_MINER_HOOKS.jpg (intentionally empty because no live candidate passed the math/capability gate)
REPORT_ZIP: reports/reportv1.5.zip
GIT_PUSH: PASS
MAIN_MERGED: NO

This V1.5 stage unlocks conservative live research behind the V1.4 gate. Source authority, evidence spans, licensing, provider failures, and replay hashes remain explicit. The first live batch is useful discovery material but not production-ready: no mined claim had an exact verifier, so zero Hook Lab previews and production pilots were created. That is an intentional honest gate, not a manufactured quota.
