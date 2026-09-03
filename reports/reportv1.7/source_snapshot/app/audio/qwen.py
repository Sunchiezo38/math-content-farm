from pathlib import Path
from app.audio.base import TTSProvider, TTSResult

class QwenTTSProvider(TTSProvider):
    def __init__(self, speaker="Ryan"): self.speaker=speaker; self._model=None
    def synthesize(self, text: str, output: Path, *, seed: int) -> TTSResult:
        try:
            import soundfile as sf, torch
            from qwen_tts import Qwen3TTSModel
        except ImportError as exc: raise RuntimeError("Qwen3-TTS local package unavailable") from exc
        if self._model is None: self._model=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", device_map="cpu", dtype=torch.float32)
        torch.manual_seed(seed); wavs,sr=self._model.generate_custom_voice(text=text,language="Russian",speaker=self.speaker,non_streaming_mode=True)
        output.parent.mkdir(parents=True,exist_ok=True); sf.write(output,wavs[0],sr,subtype="PCM_16")
        return TTSResult(output,len(wavs[0])/sr,{"provider":"qwen3-tts","model":"Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice","speaker":self.speaker,"seed":seed,"review_status":"REVIEW_ONLY"})
