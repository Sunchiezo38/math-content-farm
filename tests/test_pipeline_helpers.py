from pathlib import Path
import yaml
from app.captions.generator import segment
from app.editing.ffmpeg import final_command


def test_caption_segmentation():
    chunks = segment("один два три четыре пять шесть", 5)
    assert chunks == ["один два три четыре пять", "шесть"]


def test_ffmpeg_command_without_voice(tmp_path: Path):
    command = final_command(tmp_path/"raw.mp4", tmp_path/"captions.ass", tmp_path/"final.mp4")
    assert "-an" in command and "-shortest" not in command


def test_style_config():
    style = yaml.safe_load(Path("config/style.yaml").read_text(encoding="utf-8"))
    assert style["video"]["width"] / style["video"]["height"] == 9/16

