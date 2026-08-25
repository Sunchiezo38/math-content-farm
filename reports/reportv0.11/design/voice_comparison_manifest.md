# Voice comparison manifest

WINNER: PENDING HUMAN REVIEW

## A — NEUTRAL

- Source: `chatterbox_v3_neutral.wav`
- SHA256: `5ac63cafb8c4ae58aa66da705908754b6621dbb6ef48c09f17eba0543bf4b964`
- Raw/master duration: 13.520 / 13.520 s
- Final duration: 13.849 s
- Settings: language_id=ru, exaggeration=0.4, cfg_weight=0.45, temperature=0.8, repetition_penalty=1.2, min_p=0.05, top_p=1.0

## B — CURIOUS

- Source: `chatterbox_v3_curious.wav`
- SHA256: `d76bb45f2a499e225e1768ac10b5145c76b421f1b363605fd25e17faf16ba41d`
- Raw/master duration: 11.720 / 11.720 s
- Final duration: 11.967 s
- Settings: language_id=ru, exaggeration=0.55, cfg_weight=0.4, temperature=0.8, repetition_penalty=1.2, min_p=0.05, top_p=1.0

## C — DOCUMENTARY

- Source: `chatterbox_v3_documentary.wav`
- SHA256: `14d863894158cadba04cda40c2986454380ee13bf86c65e8ab3a0fead5ee74b9`
- Raw/master duration: 11.440 / 11.440 s
- Final duration: 11.683 s
- Settings: language_id=ru, exaggeration=0.3, cfg_weight=0.5, temperature=0.8, repetition_penalty=1.2, min_p=0.05, top_p=1.0

The three clean finals use the same design and proof logic. Only timing changes. C reuses the exact validated Task010 Documentary master/final because those artifacts already derive from the locked source and match the C timing profile byte-for-byte.
