from pathlib import Path
from app.audio.base import TTSProvider, TTSResult

class ChatterboxTTSProvider(TTSProvider):
    """Lazy local adapter. Importing Content Farm never loads model weights."""
    def __init__(self): self._model = None
    def synthesize(self, text: str, output: Path, *, seed: int) -> TTSResult:
        try:
            import soundfile as sf, torch
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        except ImportError as exc: raise RuntimeError("Chatterbox local package unavailable") from exc
        if self._model is None: self._model = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model="v3")
        torch.manual_seed(seed); wav = self._model.generate(text, language_id="ru", exaggeration=.30, cfg_weight=.50)
        output.parent.mkdir(parents=True, exist_ok=True); sf.write(output, wav.squeeze().cpu().numpy(), self._model.sr, subtype="PCM_16")
        return TTSResult(output, len(wav.squeeze())/self._model.sr, {"provider":"chatterbox", "model":"ResembleAI/chatterbox t3_model=v3", "seed":seed, "review_status":"REVIEW_ONLY"})
