# Formula Candidate Failure Audit

All 26 V1.7 candidates are listed in `candidate_audit.json` and classified below.

| Failure mode | Count |
|---|---:|
| irrelevant/non-claim formula | 3 |
| unsupported parser syntax | 3 |
| source body too shallow | 0 |

Primary failure: formula spans were present mainly in title/excerpt fields without enough semantic context; remaining spans used unsupported commands or had no relation.
