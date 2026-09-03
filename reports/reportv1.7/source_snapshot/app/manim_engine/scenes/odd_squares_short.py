import json,os
from pathlib import Path
from manim import *
from app.manim_engine.primitives import SafeAreaFrame

COLORS=["#FFD84D","#53B8FF","#68F5D2","#FF7A90"]
class OddSquaresShort(MovingCameraScene):
    def construct(self):
        self.camera.background_color="#07090D";data=json.loads(Path(os.environ["MCF_STORYBOARD"]).read_text(encoding="utf-8"));self.add(SafeAreaFrame(debug=os.getenv("MCF_DEBUG_SAFE")=="1"))
        size=1.35;layers=[];cells={}
        for n in range(1,5):
            layer=VGroup()
            for y in range(n):
                for x in range(n):
                    if max(x,y)==n-1:
                        s=Square(size,stroke_width=5,color=COLORS[n-1],fill_color=COLORS[n-1],fill_opacity=.82).move_to([(x-1.5)*size,(y-1.5)*size+.25,0]);layer.add(s);cells[(x,y)]=s
            layers.append(layer)
        whole=VGroup(*layers);counts=VGroup(*[Text(str(2*n-1),font_size=46,weight=BOLD,color=COLORS[n-1]) for n in range(1,5)]).arrange(RIGHT,buff=.55).to_edge(UP,buff=.72)
        equation=Text("",font_size=40);proof=None
        def wait_to(start,duration,relative):
            target=start+duration*relative
            if target-self.time>.02:self.wait(target-self.time)
        for index,beat in enumerate(data["beats"]):
            start=self.time;duration=beat["end_seconds"]-beat["start_seconds"]
            if index==0:
                self.play(LaggedStart(*[GrowFromCenter(x) for x in layers],lag_ratio=.08),FadeIn(counts),run_time=.65)
                wait_to(start,duration,.30);vectors=[LEFT*.36+DOWN*.25,LEFT*.12+UP*.12,RIGHT*.16+UP*.22,RIGHT*.38+DOWN*.12]
                self.play(*[layer.animate.shift(v) for layer,v in zip(layers,vectors)],run_time=.65)
                wait_to(start,duration,.65);self.play(Indicate(whole,color=WHITE,scale_factor=1.035),counts.animate.scale(1.08),run_time=.55)
            elif index==1:
                self.play(FadeOut(counts),*[FadeOut(x) for x in layers[1:]],layers[0].animate.move_to([0,.25,0]),run_time=.55)
                wait_to(start,duration,.38);self.play(LaggedStart(*[GrowFromCenter(x) for x in layers[1]],lag_ratio=.08),run_time=.62);label=Text("+3",font_size=58,weight=BOLD,color=COLORS[1]).next_to(whole,RIGHT);self.play(FadeIn(label),run_time=.25)
                wait_to(start,duration,.75);self.play(FadeOut(label),Indicate(VGroup(layers[0],layers[1]),scale_factor=1.04),run_time=.45)
            elif index==2:
                self.play(LaggedStart(*[GrowFromCenter(x) for x in layers[2]],lag_ratio=.07),run_time=.58);five=Text("+5",font_size=54,weight=BOLD,color=COLORS[2]).next_to(whole,RIGHT);self.play(FadeIn(five),run_time=.22)
                wait_to(start,duration,.42);self.play(FadeOut(five),LaggedStart(*[GrowFromCenter(x) for x in layers[3]],lag_ratio=.055),run_time=.62);seven=Text("+7",font_size=54,weight=BOLD,color=COLORS[3]).next_to(whole,RIGHT);self.play(FadeIn(seven),run_time=.22)
                wait_to(start,duration,.78);self.play(FadeOut(seven),self.camera.frame.animate.scale(.92).move_to(whole),run_time=.48)
            elif index==3:
                newest=layers[3];top=VGroup(*[cells[(x,3)] for x in range(4)]);right=VGroup(*[cells[(3,y)] for y in range(3)]);self.play(self.camera.frame.animate.scale(.78).move_to(newest),top.animate.set_fill("#FFD84D",opacity=1),run_time=.65)
                k1=Text("k",font_size=48,weight=BOLD,color="#FFD84D").next_to(top,UP);self.play(FadeIn(k1),run_time=.22)
                wait_to(start,duration,.27);self.play(right.animate.set_fill("#53B8FF",opacity=1),run_time=.55);k2=Text("k",font_size=48,weight=BOLD,color="#53B8FF").next_to(right,RIGHT);self.play(FadeIn(k2),run_time=.22)
                wait_to(start,duration,.54);corner=SurroundingRectangle(cells[(3,3)],color="#FF5C7A",buff=.05);minus=Text("−1 общий угол",font_size=32,color="#FF5C7A").next_to(newest,DOWN);self.play(Create(corner),FadeIn(minus),run_time=.5)
                wait_to(start,duration,.78);proof=Text("k + k − 1 = 2k − 1",font_size=42,weight=BOLD,color=WHITE).to_edge(DOWN,buff=.72);self.play(FadeOut(k1,k2,minus,corner),FadeIn(proof),run_time=.55)
            else:
                self.play(self.camera.frame.animate.set(width=config.frame_width).move_to(ORIGIN),run_time=.62)
                wait_to(start,duration,.30);self.play(*[layer.animate.set_fill(COLORS[i],opacity=.88) for i,layer in enumerate(layers)],Flash(whole,color="#65F58B"),run_time=.55)
                wait_to(start,duration,.62);final=Text("1 + 3 + 5 + ... + (2n − 1) = n²",font_size=40,weight=BOLD,color="#65F58B").to_edge(DOWN,buff=.72);self.play(ReplacementTransform(proof,final) if proof else FadeIn(final),run_time=.62);equation=final
            remaining=start+duration-self.time
            if remaining>.02:self.wait(remaining)
