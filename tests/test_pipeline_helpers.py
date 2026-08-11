from pathlib import Path
import pytest
import yaml
from app.captions.generator import segment
from app.editing.ffmpeg import final_command
from app.models import VoiceResult
from app.storyboard.builder import build_storyboard
from app.content.sample_content import sample_content
from app.voice.elevenlabs_client import ElevenLabsVoiceClient


def test_caption_segmentation():
    chunks = segment("один два три четыре пять шесть", 5)
    assert chunks == ["один два три четыре пять", "шесть"]


def test_ffmpeg_command_without_voice(tmp_path: Path):
    command = final_command(tmp_path/"raw.mp4", tmp_path/"captions.ass", tmp_path/"final.mp4")
    assert "-an" in command and "-shortest" not in command


def test_ffmpeg_command_with_voice(tmp_path: Path):
    command = final_command(tmp_path/"raw.mp4", tmp_path/"captions.ass", tmp_path/"final.mp4", tmp_path/"voice.mp3")
    assert "-c:a" in command and "-shortest" in command and "-an" not in command


def test_voice_duration_controls_storyboard(tmp_path: Path):
    _, script, _ = sample_content()
    voice = VoiceResult(audio_path=tmp_path/"voice.mp3", total_duration=18.0)
    storyboard = build_storyboard(script, voice)
    assert storyboard.duration == pytest.approx(18.0)


def test_voice_client_requires_local_credentials(monkeypatch):
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    monkeypatch.delenv("ELEVENLABS_VOICE_ID", raising=False)
    client = ElevenLabsVoiceClient()
    assert not client.configured
    with pytest.raises(RuntimeError, match="ELEVENLABS_VOICE_ID"):
        client.generate_voice("test", Path("unused.mp3"))


def test_style_config():
    style = yaml.safe_load(Path("config/style.yaml").read_text(encoding="utf-8"))
    assert style["video"]["width"] / style["video"]["height"] == 9/16
