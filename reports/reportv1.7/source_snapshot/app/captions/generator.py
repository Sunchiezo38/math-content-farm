from pathlib import Path
from app.models import Storyboard


def _ts(seconds: float) -> str:
    cs = round(seconds * 100)
    return f"{cs//360000}:{(cs//6000)%60:02}:{(cs//100)%60:02}.{cs%100:02}"


def segment(text: str, max_words: int = 5) -> list[str]:
    words = text.split()
    return [" ".join(words[i:i + max_words]) for i in range(0, len(words), max_words)]


def generate_ass(storyboard: Storyboard, output: Path, width=1080, height=1920, font_size=52, margin_v=300, max_words=5) -> Path:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,{font_size},&H00FFFFFF,&H000000FF,&H0007090D,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,100,180,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for scene in storyboard.scenes:
        chunks = segment(scene.caption, max_words)
        duration = scene.duration / len(chunks)
        for index, chunk in enumerate(chunks):
            start = scene.start_time + index * duration
            safe = chunk.replace("{", "(").replace("}", ")")
            events.append(f"Dialogue: 0,{_ts(start)},{_ts(start+duration)},Default,,0,0,0,,{safe}")
    output.write_text(header + "\n".join(events) + "\n", encoding="utf-8-sig")
    return output

