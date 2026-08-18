from PIL import Image
from app.utils.screen_space import colored_bbox, metric

def test_piece_color_bbox_and_metric_schema(tmp_path):
    path=tmp_path/"frame.png"; image=Image.new("RGB",(100,200),(7,9,13))
    for x in range(10,91):
        for y in range(40,81): image.putpixel((x,y),(255,90,103))
    image.save(path); assert colored_bbox(path)==(10,40,91,81)
    result=metric(path,.05,"opening")
    assert result["colored_width_px"]==81 and result["video_width"]==100 and result["purpose"]=="opening"
