from pathlib import Path
from app.compositor.ffmpeg import ffprobe
def run_video_qa(path:Path,width:int,height:int,fps:int)->dict:
    info=ffprobe(path); vs=[s for s in info["streams"] if s["codec_type"]=="video"]; aud=[s for s in info["streams"] if s["codec_type"]=="audio"]; v=vs[0]; rate=eval(v["avg_frame_rate"],{"__builtins__":{}},{})
    checks={"exists":path.exists(),"dimensions":(v["width"],v["height"])==(width,height),"fps":abs(rate-fps)<.01,"video_codec":v["codec_name"]=="h264","one_audio_stream":len(aud)==1,"audio_codec":aud and aud[0]["codec_name"]=="aac","duration_positive":float(info["format"]["duration"])>1}
    return {"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"probe":info}
