# Structured Math Extraction Gap

59 V1.5 ResearchPackets audited against their immutable source snapshots. The snapshots preserve short excerpts and metadata, but omit provider body/wikitext fields. Formula-bearing title markup was discoverable in 4/60 old documents; official body enrichment is required for the remaining corpus.

| Category | Packets | Finding | Action |
|---|---:|---|---|
| markup present in snapshot | 4 | StackExchange title MathJax spans | parse only bounded spans |
| markup omitted | 56 | no body/wikitext/MathML field | provider enrichment |
| prose-only/advanced | 59 | no safe exact claim input | remain blocked |

The full packet-level audit is preserved in the V1.6-derived classification: no source fact was rewritten.
