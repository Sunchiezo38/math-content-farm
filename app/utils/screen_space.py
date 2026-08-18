from pathlib import Path
from PIL import Image

PIECE_COLORS=((255,90,103),(83,184,255),(255,216,77),(101,245,139))

def colored_bbox(path: Path, tolerance: int = 58):
    image=Image.open(path).convert("RGB"); pixels=image.load(); xs=[]; ys=[]
    for y in range(image.height):
        for x in range(image.width):
            r,g,b=pixels[x,y]
            if any((r-tr)**2+(g-tg)**2+(b-tb)**2 <= tolerance**2 for tr,tg,tb in PIECE_COLORS):
                xs.append(x); ys.append(y)
    if not xs: return None
    return (min(xs),min(ys),max(xs)+1,max(ys)+1)

def metric(path: Path, time: float, purpose: str):
    with Image.open(path) as image: width,height=image.size
    bbox=colored_bbox(path); bw=bbox[2]-bbox[0] if bbox else 0; bh=bbox[3]-bbox[1] if bbox else 0
    return {"time":time,"purpose":purpose,"colored_bbox":bbox,"colored_width_px":bw,"colored_height_px":bh,
            "bbox_center_px":[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2] if bbox else None,
            "left_margin_px":bbox[0] if bbox else None,"right_margin_px":width-bbox[2] if bbox else None,
            "width_fraction":round(bw/width,4),"video_width":width,"video_height":height}
