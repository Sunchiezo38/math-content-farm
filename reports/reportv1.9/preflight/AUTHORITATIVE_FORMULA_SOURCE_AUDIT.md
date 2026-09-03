# Authoritative Formula Source Audit

| Provider | Decision | Official access and policy finding | V1.9 role |
|---|---|---|---|
| OEIS | ENABLE | Public OEIS search JSON is used only with a descriptive user agent, HTTPS, one request per second, a 1-result cap per query, attribution, and snapshots. The pilot does not submit or modify OEIS. | Structured sequence/formula fields |
| NIST DLMF | SKIP | DLMF pages contain authoritative equation identifiers, but its notices permit limited research/teaching copying and prohibit bulk copying/excessive downloading; its material is chiefly advanced special-function notation outside the current verifier. | Documented frontier only |
| Wikidata | OPTIONAL | Official REST/Action APIs and WDQS exist; bounded entity lookup is suitable for aliases/external IDs, not a formula-claim corpus. WDQS requires a descriptive agent and small timeout-safe queries. | Discovery/metadata only |
| MediaWiki structured math | OPTIONAL | Official revision wikitext can expose math tags, but remains revision prose rather than a database formula field. Existing V1.8 lane remains separate. | Supplemental only |
| OpenAlex / Crossref | SKIP | Official APIs are bibliographic metadata and do not supply canonical formula claims. | Discovery metadata only |
| LMFDB | SKIP | Although public and mathematical, it is not enabled here because no bounded formula-record use case was established in this audit. | Future feasibility review |

Sources consulted: OEIS public search endpoint and OEIS terms; [DLMF notices](https://dlmf.nist.gov/about/notices); [Wikidata REST API](https://www.wikidata.org/wiki/Wikidata:REST_API/en); [Wikidata query service](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service).

The OEIS use is a bounded retrieval pilot, not bulk harvesting. No provider marked SKIP is implemented.
