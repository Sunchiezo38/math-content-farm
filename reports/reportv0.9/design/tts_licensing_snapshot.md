# TTS licensing snapshot

Checked 2026-08-25. This is a factual metadata snapshot, not legal advice or a commercial-use guarantee.

| Engine/model | Upstream URL | Reported license | Code vs weights | Factual note |
|---|---|---|---|---|
| Chatterbox Multilingual V3 | https://github.com/resemble-ai/chatterbox and https://huggingface.co/ResembleAI/chatterbox | MIT | GitHub code and Hugging Face model metadata both report MIT | Actually tested with `ChatterboxMultilingualTTS`, `t3_model="v3"`, Russian language ID. Upstream states generated audio contains a Perth watermark. |
| Qwen3-TTS 0.6B CustomVoice | https://github.com/QwenLM/Qwen3-TTS and https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice | Apache-2.0 | Official code/package and model card report Apache-2.0 | Actually tested locally with official weights, Russian language, Ryan and Aiden timbres. |
| kokoro-ru | https://huggingface.co/zaakirio/kokoro-ru and https://github.com/hexgrad/kokoro | Model metadata: OpenRAIL; Kokoro code: Apache-2.0 | Different licenses | Attempted but no audio generated. Upstream explicitly says Russian weights/voices are OpenRAIL and code is Apache-2.0. The OpenRAIL label alone is not treated as commercial approval. |

Model metadata revisions captured in `qa/tts_bakeoff_metrics.json`. No model weights or caches are included in Git or this report.
