# Distinct speaker selection manifest

## A — QWEN / RYAN

- Engine/model: Qwen3-TTS / `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice`
- Model revision: `85e237c12c027371202489a0ec509ded67b5e4b5`
- Speaker: Ryan
- Source: exact Task009 `qwen3_06b_ryan.wav`
- SHA256: `83ee1cda3d3690262199ce1f7f799c0c6140423134ddec213da4c035ad9113dd`
- Format: PCM s16le, 24000 Hz, mono, 16.160 s

## B — QWEN / AIDEN

- Engine/model: Qwen3-TTS / `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice`
- Model revision: `85e237c12c027371202489a0ec509ded67b5e4b5`
- Speaker: Aiden
- Source: exact Task009 `qwen3_06b_aiden.wav`
- SHA256: `cb9407ba2a040500c915f1b50ace5d85d1416663f2e51e400806836ecdfa0c87`
- Format: PCM s16le, 24000 Hz, mono, 15.280 s

## C — KOKORO-RU / DIMA

- Engine/model: `zaakirio/kokoro-ru`
- Snapshot revision: `d649c57b239b18c4c384378127cbf01dba039bc1`
- Checkpoint: `kokoro-ru-v2-dima.pth`
- Voicepack: `voices/dima.pt`
- SHA256: `e0b346d8fea0ed8fff243914d9ccb7f788f373356e0ae4915980e7a0efbce583`
- Format: PCM s16le, 24000 Hz, mono, 13.525 s
- RuG2P OOV tokens: none

Preview processing is transparent EBU loudness normalization around -16 LUFS with a -1.5 dBTP ceiling. The normalized intermediates live only under the ignored job directory. The three published WAV candidates retain native speed and raw samples.

WINNER: PENDING HUMAN REVIEW
