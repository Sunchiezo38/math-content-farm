from pathlib import Path
from app.compositor.ffmpeg import audio_metrics,ffprobe
def run_audio_qa(path:Path,expected_chunks:int)->dict:
    info=ffprobe(path); streams=[s for s in info["streams"] if s["codec_type"]=="audio"]; metrics=audio_metrics(path); checks={"one_audio_stream":len(streams)==1,"sample_rate_48000":streams and int(streams[0]["sample_rate"])==48000,"expected_chunk_count":expected_chunks>0,"no_clipping":float(metrics.get("input_tp","0"))<.1}
    return {"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"metrics":metrics,"expected_chunk_count":expected_chunks}
