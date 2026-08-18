"""Canonical exact-circle construction and support geometry for a Reuleaux triangle."""
from __future__ import annotations
from math import atan2, cos, pi, sin, sqrt
import numpy as np

SIDE = 2.0
VERTICES = np.array([[0.0, SIDE/sqrt(3)], [-SIDE/2, -SIDE/(2*sqrt(3))], [SIDE/2, -SIDE/(2*sqrt(3))]])
ARC_SPECS = ((0, 1, 2), (2, 0, 1), (1, 2, 0))  # center, endpoint, endpoint


def signed_minor_delta(start: float, end: float) -> float:
    return (end-start+pi) % (2*pi)-pi


def arc_angles(spec: tuple[int, int, int]) -> tuple[float, float]:
    c, i, j = spec
    start = atan2(*(VERTICES[i]-VERTICES[c])[::-1])
    end = atan2(*(VERTICES[j]-VERTICES[c])[::-1])
    return start, signed_minor_delta(start, end)


def boundary_points(samples_per_arc: int = 720) -> np.ndarray:
    points=[]
    for spec in ARC_SPECS:
        c, _, _ = spec; start, delta = arc_angles(spec)
        for angle in np.linspace(start, start+delta, samples_per_arc, endpoint=False):
            points.append(VERTICES[c] + SIDE*np.array([cos(angle), sin(angle)]))
    return np.asarray(points)


def rotate(points: np.ndarray, theta: float) -> np.ndarray:
    matrix=np.array([[cos(theta), -sin(theta)], [sin(theta), cos(theta)]])
    return points @ matrix.T


def support_corrected(theta: float, scale: float = 1.0, samples_per_arc: int = 720) -> tuple[np.ndarray, float, np.ndarray, np.ndarray]:
    points=rotate(boundary_points(samples_per_arc), theta)*scale
    lo=float(points[:,0].min()); hi=float(points[:,0].max()); shift=-(lo+hi)/2
    points[:,0]+=shift
    # Deterministic first extremum: exact contact, stable until the analytic support changes.
    left=points[int(np.argmin(points[:,0]))]
    right=points[int(np.argmax(points[:,0]))]
    return points, shift, left, right


def support_width(theta: float, samples_per_arc: int = 1440) -> float:
    points=rotate(boundary_points(samples_per_arc), theta)
    return float(points[:,0].max()-points[:,0].min())
