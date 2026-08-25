STATUS: PASS — ready for human A/B/C selection
BASELINE_SHA: f7d15655d475f148102e8b1238d6237c99abbc70
BRANCH: feat/reuleaux-short-v01
HEAD_SHA: 31cd1a5b16ea308bd1eb2bb62e473aca1056c9eb (Task011 content commit; followed only by report ZIP/metadata)
COMMITS_ADDED: 2 (three-variant production + report ZIP/metadata)
TESTS: 18 passed

A_LABEL: NEUTRAL
A_SOURCE_SHA256: 5ac63cafb8c4ae58aa66da705908754b6621dbb6ef48c09f17eba0543bf4b964
A_HASH_MATCH: YES
A_RAW_DURATION: 13.520 s
A_FINAL_VIDEO: media/final_A_NEUTRAL.mp4 (13.849 s)

B_LABEL: CURIOUS
B_SOURCE_SHA256: d76bb45f2a499e225e1768ac10b5145c76b421f1b363605fd25e17faf16ba41d
B_HASH_MATCH: YES
B_RAW_DURATION: 11.720 s
B_FINAL_VIDEO: media/final_B_CURIOUS.mp4 (11.967 s)

C_LABEL: DOCUMENTARY
C_SOURCE_SHA256: 14d863894158cadba04cda40c2986454380ee13bf86c65e8ab3a0fead5ee74b9
C_HASH_MATCH: YES
C_RAW_DURATION: 11.440 s
C_FINAL_VIDEO: media/final_C_DOCUMENTARY.mp4 (11.683 s)

COMPARISON_VIDEO: media/VOICE_COMPARISON_A_B_C.mp4
AUDIO_ONLY_COMPARISON: media/VOICE_COMPARISON_AUDIO_ONLY.mp3

A_VISUAL_QA: PASS — shared exact geometry, fixed rails, two switches, semantic overlap, text-free loop
B_VISUAL_QA: PASS — shared exact geometry, fixed rails, two switches, semantic overlap, text-free loop
C_VISUAL_QA: PASS — Task010 validated render, two switches, semantic overlap, text-free loop

A_AUDIO_QA: PASS — native duration, -16.29 LUFS, -1.50 dBTP, AAC 48 kHz mono
B_AUDIO_QA: PASS — native duration, -16.39 LUFS, -1.46 dBTP, AAC 48 kHz mono
C_AUDIO_QA: PASS — native duration, -15.96 LUFS, -1.50 dBTP, AAC 48 kHz mono

SECRET_SCAN: PASS — no credentials, model weights, or caches packaged
REPORT_V011_ON_GITHUB: https://github.com/Sunchiezo38/math-content-farm/tree/feat/reuleaux-short-v01/reports/reportv0.11
REPORT_V011_ZIP: reports/reportv0.11.zip
GIT_PUSH: PASS — origin/feat/reuleaux-short-v01
MAIN_MERGED: NO

WINNER:
PENDING HUMAN REVIEW

All clean finals are 1080x1920, 60 fps H.264 with exactly one intended 48 kHz mono AAC stream. The sources have identical narration wording and remain byte-locked. Each candidate has its own measured alignment and native-duration master. The comparison does not infer a winner from metrics.
