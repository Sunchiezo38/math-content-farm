from math import atan2,cos,pi,sin,sqrt
import numpy as np
from manim import *
from experiments.geometry_hook_lab.common import *

SIDE=2.0
VERTICES=np.array([[0,SIDE/sqrt(3)],[-SIDE/2,-SIDE/(2*sqrt(3))],[SIDE/2,-SIDE/(2*sqrt(3))]])
def reuleaux_points(samples=90):
    points=[]
    for center,i,j in ((VERTICES[0],1,2),(VERTICES[2],0,1),(VERTICES[1],2,0)):
        a=atan2(*(VERTICES[i]-center)[::-1]);b=atan2(*(VERTICES[j]-center)[::-1]);d=(b-a+pi)%(2*pi)-pi
        for t in np.linspace(a,a+d,samples,endpoint=False): points.append(center+SIDE*np.array([cos(t),sin(t)]))
    return np.array(points)
def support_width(theta,points=None):
    p=reuleaux_points(180) if points is None else points; u=np.array([cos(theta),sin(theta)]);v=p@u;return float(v.max()-v.min())

class ReuleauxHook(PortraitHook):
    def construct(self):
        raw=reuleaux_points(120)*3.0; tracker=ValueTracker(0); rails=VGroup(Line(LEFT*3.05+DOWN*5.8,LEFT*3.05+UP*5.8,color=WHITE2,stroke_width=7),Line(RIGHT*3.05+DOWN*5.8,RIGHT*3.05+UP*5.8,color=WHITE2,stroke_width=7))
        def shape():
            a=tracker.get_value();rot=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]]);p=raw@rot.T;shift=-(p[:,0].min()+p[:,0].max())/2;p[:,0]+=shift
            mob=VMobject(fill_color="#53B8FF",fill_opacity=.92,stroke_color=WHITE2,stroke_width=5);mob.set_points_as_corners([RIGHT*x+UP*y for x,y in p]+[RIGHT*p[0,0]+UP*p[0,1]]);return mob
        shape_m=always_redraw(shape)
        def dots():
            a=tracker.get_value();rot=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]]);p=raw@rot.T;shift=-(p[:,0].min()+p[:,0].max())/2;p[:,0]+=shift;return VGroup(Dot(RIGHT*p[p[:,0].argmin(),0]+UP*p[p[:,0].argmin(),1],color=YELLOW,radius=.11),Dot(RIGHT*p[p[:,0].argmax(),0]+UP*p[p[:,0].argmax(),1],color=YELLOW,radius=.11))
        contacts=always_redraw(dots);self.add(rails,shape_m,contacts);self.wait(.2);self.play(tracker.animate.set_value(4*pi/3),run_time=3.05,rate_func=linear)
        hook=title("ШИРИНА НЕ МЕНЯЕТСЯ",52,YELLOW).set_width(6.8).move_to(UP*6.1);self.play(GrowFromCenter(hook),run_time=.25);self.play(tracker.animate.increment_value(pi/5),run_time=.45,rate_func=linear);self.wait(.25)
