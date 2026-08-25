# Kokoro-RU environment fix

- Python: CPython 3.12.10 in isolated `F:\tts-envs\kokoro-ru-py312`
- Project Python/runtime: unchanged
- eSpeak NG: 1.52.0, installed non-interactively after no existing installation was found
- Resolved native library: `C:\Program Files\eSpeak NG\libespeak-ng.dll`
- Runtime variable: `PHONEMIZER_ESPEAK_LIBRARY` set only for the process
- Kokoro package: 0.9.4
- RuG2P source/model snapshot: `zaakirio/kokoro-ru` revision `d649c57b239b18c4c384378127cbf01dba039bc1`
- External model/cache root: `F:\tts-model-cache`; not committed or packaged
- RuG2P initialization: PASS
- Exact narration phonemization: PASS, 275 IPA characters, zero OOV tokens
- Dima generation: PASS, CPU local inference, 324600 samples at 24000 Hz

Windows fix: upstream `ru_g2p.py` used `Path.read_text()` without an encoding for `kokoro-config.json`, which selected the Windows cp1251 locale and failed on UTF-8 vocabulary characters. The external cached copy was minimally changed to `read_text(encoding="utf-8")`. No model or voice data changed.

PowerShell reported the successful synthesis command as nonzero because PyTorch warnings arrived on stderr. The structured result and WAV were produced; the generation log retains both warnings and result for audit.
