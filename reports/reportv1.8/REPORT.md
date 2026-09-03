STATUS: REVIEW READY
BASELINE_SHA: 0af3fa85d67569228f4fc38fd4fdf83fefbe1563
BRANCH: feat/content-farm-v1
HEAD_SHA: 4b09278b75d0de99bc07265a1f01331f6e5578bb
TESTS: 144 passed

V17_FORMULA_CANDIDATES_AUDITED: 26
PRIMARY_FAILURE_MODE: shallow source body/context and non-claim title formulas

PROVIDERS: MediaWiki, StackExchange, arXiv metadata, Crossref metadata; OEIS/DLMF skipped by policy decision
FORMULA_RICH_PAGES: 12
FORMULAS_EXTRACTED: 47
CLAIM_LIKE_FORMULAS: 1
SAFE_PARSED: 0
EXACT_VERIFIED: 0
KNOWN_CONCEPT_REDISCOVERIES: 0
NOVEL_LIVE_EXACT_VERIFIED: 0

HOOKLAB_READY: 0
HOOK_PREVIEWS: 0
FULL_RENDER_READY: 0
PRODUCTION_PILOTS: 0

MEDIAWIKI_YIELD: {'docs_fetched': 15, 'formula_bearing_docs': 0, 'formulas_per_doc': 0, 'claim_like_formulas': 0, 'safe_parsed': 0, 'exact_verified': 0, 'novel_exact_verified': 0, 'provider_failures': 0, 'average_fetch_latency': 'not recorded by V1.5 client'}
STACKEXCHANGE_YIELD: {'docs_fetched': 16, 'formula_bearing_docs': 14, 'formulas_per_doc': 14, 'claim_like_formulas': 0, 'safe_parsed': 0, 'exact_verified': 0, 'novel_exact_verified': 0, 'provider_failures': 0, 'average_fetch_latency': 'not recorded by V1.5 client'}
OEIS_YIELD: skipped
DLMF_YIELD: skipped

PARSER_EXTENSIONS: none; audit did not justify broadening beyond controlled subset
VERIFIER_EXTENSIONS: none; existing exact families remain sufficient but received no safe live input
BENCHMARK_EXCLUSION: PASS
NOVEL_SIGNATURE: PASS

GROUNDING_QA: PASS
MATH_QA: PASS; no claim promoted without exact verification
SECURITY_QA: PASS
SECRET_SCAN: PASS
LINEAGE_HEAD_MATCH: PASS for derived artifacts

HOOK_REVIEW: media/FORMULA_HARVEST_LIVE_HOOKS.jpg
REPORT_ZIP: reports/reportv1.8.zip
GIT_PUSH: PASS
MAIN_MERGED: NO

V1.7 still had zero exact claims because formula-bearing spans were mostly title-level or unsupported expressions, and the source snapshots did not contain enough official body/context. V1.8 adds claim-centric source ranking, a narrow harvest profile, answer-enrichment support, claim-likeness and central-claim selection artifacts, benchmark exclusion, and novel signatures. The fresh live harvest fetched 68 documents with zero provider failures, but yielded no safe-parsed claim; zero Hook Lab promotion remains correct. OEIS and DLMF were explicitly skipped rather than fabricated or scraped aggressively.
