#!/usr/bin/env python3
"""Builds ui/desktop/src/distro/icons/glyphs.json, the Void glyph set.

Glyphs are monoline line art on a 24 grid. Each one carries a small triangle
(the family signature), placed in one of three ways so it always lines up:
flush with a line end with its base along the line (`flag`), tucked into a
corner symmetric about the bisector (`nest`), or centred in an enclosed shape
(`tri_mark`). Round shapes are soft hexagons and directional shapes lean on 60°
triangles. The Figma Glyph component set is
generated from the JSON this script writes, so edit glyphs here, rerun it, then
update Figma.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "ui/desktop/src/distro/icons/glyphs.json"
STROKE = 1.6


def f(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(p) -> str:
    return f"{f(p[0])} {f(p[1])}"


def polar(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def soft_poly(points, soften=0.28, closed=True, start=0, skip_last=0.0):
    """Polygon with rounded corners. `start` picks the first vertex; with
    `closed=False` the outline stops `skip_last` of the way before its start,
    leaving a gap for the line to continue elsewhere."""
    n = len(points)
    pts = points[start:] + points[:start]
    segs = []
    first = lerp(pts[0], pts[1], soften)
    d = f"M{pt(first)}"
    for i in range(1, n + (1 if closed else 0)):
        v = pts[i % n]
        prev, nxt = pts[i - 1], pts[(i + 1) % n]
        a = lerp(v, prev, soften)
        b = lerp(v, nxt, soften)
        segs.append(f"L{pt(a)}Q{pt(v)} {pt(b)}")
    d += "".join(segs)
    if closed:
        d += "Z"
    elif skip_last:
        end = lerp(pts[0], pts[-1], skip_last)
        d += f"L{pt(end)}"
    else:
        d += f"L{pt(lerp(pts[0], pts[-1], soften))}"
    return d


def hex_points(c=(12, 12), r=8.6, rot=-90):
    return [polar(c, r, rot + 60 * i) for i in range(6)]


def hexagon(c=(12, 12), r=8.6, soften=0.3, gap=None, rot=-90):
    """Soft pointy-top hexagon. `gap=(vertex, fraction)` leaves the edge before
    `vertex` partly open."""
    pts = hex_points(c, r, rot)
    if gap is None:
        return soft_poly(pts, soften)
    vertex, frac = gap
    return soft_poly(pts, soften, closed=False, start=vertex, skip_last=frac)


def tri(p, deg, s=3.4, side=1):
    """The family signature: a small equilateral triangle whose base sits on a
    line at `p` heading `deg`, apex to `side` (+1 left of travel, -1 right)."""
    b = polar(p, s, deg)
    apex = polar(p, s, deg - 60 * side)
    return f"M{pt(p)}L{pt(b)}L{pt(apex)}Z"


def tri_mark(c, s=3.6, deg=-90):
    """Free-standing small triangle centred on `c`, pointing `deg`."""
    pts = [polar(c, s / math.sqrt(3), deg + 120 * i) for i in range(3)]
    return f"M{pt(pts[0])}L{pt(pts[1])}L{pt(pts[2])}Z"


def ang(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def flag(end, toward, s=2.8, side=None, centre=(12, 12)):
    """Signature triangle flush with a line end: its base runs from `end`
    along the line toward `toward`, so the angle always matches the line. The
    apex goes on the side away from `centre` unless `side` says otherwise."""
    deg = ang(end, toward)
    if side is None:
        left, right = polar(end, s, deg - 60), polar(end, s, deg + 60)
        side = 1 if math.dist(left, centre) >= math.dist(right, centre) else -1
    return tri(end, deg, s, side)


def nest(vertex, deg, s=3.2):
    """Triangle tucked into a corner: apex on `vertex`, pointing `deg`, so it
    sits symmetric about the corner's bisector."""
    b1 = polar(vertex, s, deg + 150)
    b2 = polar(vertex, s, deg - 150)
    return f"M{pt(vertex)}L{pt(b1)}L{pt(b2)}Z"


def soft_corner(c, r, deg, soften=0.3):
    """Where a soft hexagon's rounded corner at `deg` actually lies, so lines
    can join the outline there."""
    v = polar(c, r, deg)
    a, b = lerp(v, polar(c, r, deg - 60), soften), lerp(v, polar(c, r, deg + 60), soften)
    return (0.25 * a[0] + 0.5 * v[0] + 0.25 * b[0], 0.25 * a[1] + 0.5 * v[1] + 0.25 * b[1])


def dashed_hexagon(c=(12, 12), r=8.6, keep=0.5):
    pts = hex_points(c, r)
    trim = (1 - keep) / 2
    return "".join(
        f"M{pt(lerp(pts[i], pts[(i + 1) % 6], trim))}L{pt(lerp(pts[i], pts[(i + 1) % 6], 1 - trim))}"
        for i in range(6)
    )


def triangle(c, r, deg=-90, soften=0.22):
    return soft_poly([polar(c, r, deg + 120 * i) for i in range(3)], soften)


HEX = hexagon()
G: dict[str, dict] = {}


def glyph(name: str, meaning: str, *parts: str) -> None:
    G[name] = {"meaning": meaning, "d": "".join(parts)}


def turned(name: str, base: str, deg: int, meaning: str) -> None:
    G[name] = {"meaning": meaning, "base": base, "rotate": deg}


# Actions
glyph("x", "close, dismiss", "M6 18C9.5 14.5 14.5 9.5 18 6", "M6.4 6.4C9.7 9.7 14.3 14.3 17.6 17.6", flag((6.4, 6.4), (17.6, 17.6), 3.2, -1))
glyph("plus", "add, new", "M12 4.5C12 9 12 15 12 19.5", "M4.5 12C9 12 15 12 19.5 12", flag((19.5, 12), (12, 12), 3.2, -1))
glyph("check", "done, confirm", "M4.2 12.6C6 14.4 7.8 16.3 9.6 18.2C12.4 13.4 15.6 9.4 19.8 5.8", flag((4.2, 12.6), (9.6, 18.2), 3.0))
glyph("chevron-down", "expand, open below", "M5.8 9.2L12 15.4L18.2 9.2", nest((12, 15.4), 90, 2.6))
turned("chevron-up", "chevron-down", 180, "collapse, open above")
turned("chevron-right", "chevron-down", -90, "next, drill in")
turned("chevron-left", "chevron-down", 90, "back, previous")
glyph("arrow-up", "send, move up", "M12 20C12 15.4 12 10.6 12 6", triangle((12, 7.4), 3.8, -90))
turned("arrow-down", "arrow-up", 180, "scroll down, move down")
turned("arrow-left", "arrow-up", -90, "back")
glyph("send", "send message", "M4 11.4C9.6 8.8 14.8 6.6 20 4.4C18 9.6 15.8 14.8 13.4 20C12.4 17.4 11.6 15 10.8 12.8C8.6 12.4 6.2 11.9 4 11.4Z", "M10.8 12.8C13.8 10 16.8 7.2 20 4.4")
glyph("trash", "delete", "M4.5 7.2C9.5 7 14.5 7 19.5 7.2", "M9.4 7.1C9.4 5 10.4 4.2 12 4.2S14.6 5 14.6 7.1", "M6.4 7.2C6.9 11.4 7.3 15.6 7.8 19.6C8 20.2 8.4 20.4 9 20.4H15C15.6 20.4 16 20.2 16.2 19.6C16.7 15.6 17.1 11.4 17.6 7.2", tri_mark((12, 13.8), 3.2, 90))
glyph("edit", "edit", "M4.6 19.4C5 18 5.2 16.6 5.6 15.2C8.6 12.2 12 8.8 15.4 5.4C16.2 4.6 17.4 4.6 18.2 5.4L18.6 5.8C19.4 6.6 19.4 7.8 18.6 8.6C15.2 12 11.8 15.4 8.8 18.4C7.4 18.8 6 19 4.6 19.4", "M13.6 7.2C14.8 8.4 15.6 9.2 16.8 10.4", nest((4.6, 19.4), 135, 2.6))
glyph("copy", "copy", "M9 9.2C12.6 9 16.2 9 19.6 9.2C19.8 12.8 19.8 16.4 19.6 19.8C16 20 12.4 20 9 19.8C8.8 16.4 8.8 12.8 9 9.2Z", "M15.2 9.1C15.2 7.6 15.2 6 15 4.4C11.6 4.2 8 4.2 4.6 4.4C4.4 7.8 4.4 11.4 4.6 14.8C6 15 7.4 15 8.9 15", tri_mark((14.3, 14.5), 3.2, -90))
glyph("save", "save", "M5 4.6C8.6 4.4 12 4.4 15.4 4.6L19.4 8.6C19.6 12.4 19.6 16 19.4 19.4C14.6 19.6 9.8 19.6 5 19.4C4.8 14.4 4.8 9.6 5 4.6Z", "M8.4 4.6C8.4 6 8.4 7.4 8.6 8.6C10.6 8.8 12.6 8.8 14.6 8.6", "M8 19.4C8 17.6 8 16 8.2 14.4C10.6 14.2 13.4 14.2 15.8 14.4C16 16 16 17.6 16 19.4", tri_mark((12, 16.9), 3.0, -90))
glyph("download", "download", "M12 4C12 7.6 12 11 12 13.6", triangle((12, 13.4), 3.6, 90), "M4.6 19.6C9.6 19.4 14.4 19.4 19.4 19.6")
glyph("upload", "upload", "M12 19.4C12 15.4 12 11.6 12 8.4", triangle((12, 7.4), 3.6, -90), "M4.6 19.6C6.6 19.4 8.6 19.4 10.2 19.5M13.8 19.5C15.4 19.4 17.4 19.4 19.4 19.6")
glyph("refresh", "refresh, retry", "M19.2 9C17.8 5.8 15 4 12 4C8.2 4 5.4 6.6 4.6 10", "M4.8 15C6.2 18.2 9 20 12 20C15.8 20 18.6 17.4 19.4 14", flag((19.2, 9), (17.8, 5.8), 3.4), flag((4.8, 15), (6.2, 18.2), 3.4))
glyph("rotate-ccw", "undo, reset", "M4.6 9.6C5.8 6.4 8.6 4.2 12 4.2C16.4 4.2 19.8 7.6 19.8 12S16.4 19.8 12 19.8C9.4 19.8 7.2 18.6 5.8 16.6", flag((4.6, 9.6), (5.8, 6.4), 3.4))
glyph("history", "history", "M4.6 9.6C5.8 6.4 8.6 4.2 12 4.2C16.4 4.2 19.8 7.6 19.8 12S16.4 19.8 12 19.8C9.4 19.8 7.2 18.6 5.8 16.6", flag((4.6, 9.6), (5.8, 6.4), 3.4), "M12 8C12 9.6 12 11 12.2 12.4C13.2 13.2 14.2 13.8 15.2 14.4")
glyph("external-link", "open outside the app", "M10.4 5C8.8 5 7.2 5 5.4 5.2C5.2 9.6 5.2 14.2 5.4 18.6C9.8 18.8 14.4 18.8 18.8 18.6C19 16.8 19 15.2 19 13.6", "M12.6 11.4C14.6 9.4 16.6 7.4 18.4 5.6", triangle((18.4, 5.6), 3.2, -45))
SEARCH_JOIN = soft_corner((10.4, 10.4), 6.4, 45, 0.32)
glyph("search", "search", hexagon((10.4, 10.4), 6.4, 0.32, rot=-75), f"M{pt(SEARCH_JOIN)}L20 20", flag(SEARCH_JOIN, (20, 20), 2.8, -1))
glyph("eye", "view, read", "M2.8 12C5 7.8 8.2 5.8 12 5.8S19 7.8 21.2 12C19 16.2 15.8 18.2 12 18.2S5 16.2 2.8 12Z", tri_mark((12, 12), 5.2, -90))
glyph("log-in", "sign in", "M14.2 4.6C15.6 4.4 17 4.4 18.4 4.6C19.2 4.8 19.4 5.2 19.4 6V18C19.4 18.8 19.2 19.2 18.4 19.4C17 19.6 15.6 19.6 14.2 19.4", "M4.4 12C7.4 12 10.4 12 12.4 12", triangle((12.6, 12), 3.4, 0))
glyph("play", "run, play", triangle((10.6, 12), 8.2, 0, 0.2), tri_mark((10.6, 12), 3.6, 0))
glyph("pause", "pause", "M8.4 5.4C8.2 9.8 8.2 14.2 8.4 18.6", "M15.6 5.4C15.8 9.8 15.8 14.2 15.6 18.6")
glyph("square", "stop", soft_poly([(5.6, 5.6), (18.4, 5.6), (18.4, 18.4), (5.6, 18.4)], 0.18))
glyph("zap", "quick, power", "M13.4 3.4C10.8 6.8 8.2 10.2 5.6 13.6C7.6 13.6 9.6 13.6 11.4 13.6C10.8 16 10.4 18.4 9.8 20.6C12.6 17 15.4 13.4 18.2 9.8C16.2 9.8 14.2 9.8 12.4 9.8C12.8 7.6 13.2 5.6 13.4 3.4Z")
glyph("sparkles", "AI, generate", "M11 3.4C11.6 7.6 13.8 10 18.4 10.8C13.8 11.6 11.6 14 11 19.4C10.2 14 8 11.6 3.4 10.8C8 10 10.2 7.6 11 3.4Z", tri_mark((18.4, 18.2), 3.6, -90), tri_mark((18.6, 4.6), 2.6, 90))
glyph("maximize", "maximise", "M14.4 4.2C16.2 4.2 18 4.2 19.8 4.2C19.8 6 19.8 7.8 19.8 9.6", "M19.8 4.2C17.8 6.2 15.8 8.2 13.8 10.2", "M9.6 19.8C7.8 19.8 6 19.8 4.2 19.8C4.2 18 4.2 16.2 4.2 14.4", "M4.2 19.8C6.2 17.8 8.2 15.8 10.2 13.8", tri_mark((12, 12), 3.4, -45))
glyph("picture-in-picture", "pop out, picture in picture", "M20.4 11C20.6 9.4 20.6 7.6 20.4 5.8C20.2 5 19.8 4.6 19 4.6C14.4 4.4 9.6 4.4 5 4.6C4.2 4.6 3.8 5 3.6 5.8C3.4 9.8 3.4 14.2 3.6 18.2C3.8 19 4.2 19.4 5 19.4C6.6 19.6 8.2 19.6 10 19.4", hexagon((17.2, 16.6), 3.8, 0.3, rot=0))

# Status and alerts (round things are soft hexagons)
glyph("alert-triangle", "warning", triangle((12, 13.4), 9.6, -90, 0.2), "M12 9.2C12 10.6 12 12.2 12 13.6", tri_mark((12, 16.8), 2.8, -90))
glyph("alert-circle", "error, attention", HEX, "M12 7.4C12 9.2 12 11 12 12.6", tri_mark((12, 15.9), 2.4, 90))
glyph("info", "information", HEX, "M12 11.2C12 12.8 12 14.6 12 16.6", tri_mark((12, 8), 2.4, 90))
glyph("circle", "status, empty", HEX)
glyph("circle-dot-dashed", "pending, in progress", dashed_hexagon(), tri_mark((12, 12), 3.6, -90))
glyph("check-circle", "success", HEX, "M8 12.2C9 13.2 10 14.2 10.8 15.2C12.4 12.8 14.2 10.6 16.2 8.6")
glyph("clock", "time", HEX, "M12 7.6C12 9.2 12 10.6 12 12L15.4 14", flag((15.4, 14), (12, 12), 2.6))
glyph("loader", "loading", "M12 3.6C16.6 3.6 20.4 7.4 20.4 12S16.6 20.4 12 20.4C8.2 20.4 5.2 18 4 14.6", "M4.6 9.2C5.2 7.8 6 6.8 7 5.8", flag((12, 3.6), (16.6, 3.6), 3.0))

# Navigation, layout and controls
glyph("settings", "settings", hexagon((12, 12), 7.0, 0.34), hexagon((12, 12), 2.8, 0.3, rot=-60), "".join(f"M{pt(polar((12, 12), 7.0, -90 + 60 * i))}L{pt(polar((12, 12), 9.6, -90 + 60 * i))}" for i in range(6)))
glyph("sliders", "adjust, preferences", "M4 7C7 7 10 7 20 7", "M4 12C9 12 14 12 20 12", "M4 17C6 17 8 17 20 17", tri_mark((9, 7), 4.0, 90), tri_mark((15.4, 12), 4.0, -90), tri_mark((7.2, 17), 4.0, 90))
glyph("panel-left", "toggle sidebar", "M5.4 4.6C9.8 4.4 14.2 4.4 18.6 4.6C19.4 4.6 19.6 5 19.6 5.8C19.8 9.8 19.8 14.2 19.6 18.2C19.6 19 19.4 19.4 18.6 19.4C14.2 19.6 9.8 19.6 5.4 19.4C4.6 19.4 4.4 19 4.4 18.2C4.2 14.2 4.2 9.8 4.4 5.8C4.4 5 4.6 4.6 5.4 4.6Z", "M9.6 4.6C9.4 9.6 9.4 14.4 9.6 19.4", tri_mark((7, 8.4), 2.6, 0))
glyph("grip-vertical", "drag handle", tri_mark((9, 6), 3.2, -90), tri_mark((15, 6), 3.2, 90), tri_mark((9, 12), 3.2, 90), tri_mark((15, 12), 3.2, -90), tri_mark((9, 18), 3.2, -90), tri_mark((15, 18), 3.2, 90))
glyph("moon", "dark, night", "M19.6 14.6C18.4 18 15.2 20.4 11.6 20.4C7 20.4 3.6 16.8 3.6 12.4C3.6 8.6 6.2 5.4 9.8 4.4C8.6 9.8 12.6 15.6 19.6 14.6Z", tri_mark((17.2, 6.4), 3.0, -90))
glyph("sun", "light, day", hexagon((12, 12), 4.0, 0.34), "M12 2.8V5.2M12 18.8V21.2M2.8 12H5.2M18.8 12H21.2M5.5 5.5L7.2 7.2M16.8 16.8L18.5 18.5M5.5 18.5L7.2 16.8M16.8 7.2L18.5 5.5")
glyph("lock", "locked, secure", "M5.2 10.8C9.8 10.6 14.2 10.6 18.8 10.8C19 13.8 19 16.6 18.8 19.4C14.2 19.6 9.8 19.6 5.2 19.4C5 16.6 5 13.8 5.2 10.8Z", "M8 10.8C8 9.6 8 8.4 8.2 7.4C8.8 5.4 10.2 4.2 12 4.2S15.2 5.4 15.8 7.4C16 8.4 16 9.6 16 10.8", tri_mark((12, 15.2), 3.4, 90))
KEY_JOIN = soft_corner((7.8, 16), 3.8, -45, 0.32)
glyph("key", "key, credential", hexagon((7.8, 16), 3.8, 0.32, rot=-45), f"M{pt(KEY_JOIN)}L19 4.8", flag((15.8, 8), KEY_JOIN, 2.8, -1))
KEY_ROUND_JOIN = soft_corner((15.2, 8.8), 5.2, 135, 0.32)
glyph("key-round", "credential", hexagon((15.2, 8.8), 5.2, 0.32, rot=-45), f"M{pt(KEY_ROUND_JOIN)}L4 20", flag((6.8, 17.2), KEY_ROUND_JOIN, 2.6, -1))
glyph("power-off", "turn off", "M12 3.6C12 6 12 8.4 12 10.6", "M7.4 6.2C5.4 7.8 4.2 10 4.2 12.6C4.2 16.8 7.6 20.2 12 20.2S19.8 16.8 19.8 12.6C19.8 10 18.6 7.8 16.6 6.2", flag((12, 3.6), (12, 10.6), 2.8, -1))
glyph("audio-lines", "audio, dictation", "M4 10.4C4 11.4 4 12.6 4 13.6", "M8 6.4C8.2 10.2 8.2 13.8 8 17.6", "M12 9C12 11 12 13 12 15", "M16 4.4C16.2 9.4 16.2 14.6 16 19.6", "M20 9.6C20 11.2 20 12.8 20 14.4", flag((12, 15), (12, 9), 2.4, -1))
glyph("mic", "voice input", "M12 3.6C13.8 3.6 15 4.8 15 6.6V11.2C15 13 13.8 14.2 12 14.2S9 13 9 11.2V6.6C9 4.8 10.2 3.6 12 3.6Z", "M5.8 11C6 14.6 8.6 17.4 12 17.4S18 14.6 18.2 11", "M12 17.4C12 17.8 12 18.1 12 18.4", "M12 18.4L13.85 20.6H10.15Z")
glyph("mic-off", "voice input off", "M12 3.6C13.8 3.6 15 4.8 15 6.6V11.2C15 13 13.8 14.2 12 14.2S9 13 9 11.2V6.6C9 4.8 10.2 3.6 12 3.6Z", "M5.8 11C6 14.6 8.6 17.4 12 17.4S18 14.6 18.2 11", "M12 17.4C12 18.6 12 19.6 12 20.6", "M4 4C9.6 9.6 14.8 14.8 20.4 20.4")

# Files, folders and storage
FILE = "M14 3.6C11.4 3.4 8.6 3.4 6 3.6C5.2 3.6 5 4 5 4.8C4.8 9.6 4.8 14.4 5 19.2C5 20 5.2 20.4 6 20.4C10 20.6 14 20.6 18 20.4C18.8 20.4 19 20 19 19.2C19.2 15.6 19.2 12 19 8.6C17.4 6.8 15.8 5.2 14 3.6Z"
FOLD = "M14 3.6C14 5.4 14 7 14.2 8.4C15.8 8.6 17.4 8.6 19 8.6"
glyph("file-text", "document", FILE, FOLD, "M8.6 13C10.8 13 13.2 13 15.4 13", "M8.6 16.4C10 16.4 11.6 16.4 13 16.4", tri_mark((9.4, 9.4), 2.8, 0))
glyph("file-plus", "new file", FILE, FOLD, "M12 11.4C12 13.4 12 15.4 12 17.4", "M9 14.4C11 14.4 13 14.4 15 14.4")
glyph("file-edit", "edit file", "M12.6 20.5C10.4 20.6 8.2 20.6 6 20.4C5.2 20.4 5 20 5 19.2C4.8 14.4 4.8 9.6 5 4.8C5 4 5.2 3.6 6 3.6C8.6 3.4 11.4 3.4 14 3.6C15.8 5.2 17.4 6.8 19 8.6C19.1 9.4 19.1 10.2 19 11", FOLD, "M13.8 20.4C14 19.4 14.2 18.4 14.4 17.4C15.8 16 17.2 14.6 18.6 13.2C19.2 12.6 20 12.6 20.6 13.2C21.2 13.8 21.2 14.6 20.6 15.2C19.2 16.6 17.8 18 16.4 19.4C15.6 19.8 14.6 20.2 13.8 20.4Z")
glyph("scroll-text", "log, transcript", "M8 20.4C11.6 20.6 14.8 20.6 18 20.4C19.2 20.4 20 19.6 20 18.4V6.4", "M8 20.4C6.8 20.4 6 19.6 6 18.4C6.2 14 6.2 9.8 6 5.6C6 4.4 5.2 3.6 4 3.6C8 3.4 11.8 3.4 15.6 3.6C16.8 3.6 17.6 4.4 17.6 5.6C17.8 10 17.8 14.2 17.6 18.4", "M9.8 8.6C11.4 8.6 13 8.6 14.6 8.6", "M9.8 12C11.2 12 12.8 12 14.2 12", "M9.8 15.4C10.8 15.4 11.8 15.4 12.8 15.4", flag((4, 3.6), (8, 3.5), 2.4, 1))
glyph("folder-open", "open folder", "M4 18.6C3.8 14.2 3.8 9.6 4 5.2C4 4.6 4.4 4.4 5 4.4H9.4L11.4 6.8H18C18.8 6.8 19 7.2 19 8V10", "M4 18.6C5 15.8 6 13 7.2 10.4C7.4 10 7.8 9.8 8.4 9.8H20.4C21 9.8 21.4 10.4 21.2 11C20.4 13.6 19.4 16.2 18.4 18.8C18.2 19.4 17.8 19.6 17.2 19.6H5Z")
glyph("folder-dot", "working directory", "M4 18.4C3.8 14 3.8 9.6 4 5.2C4 4.6 4.4 4.4 5 4.4H9.4L11.4 6.8H19C19.8 6.8 20 7.2 20 8C20.2 11.4 20.2 15 20 18.4C20 19.2 19.8 19.6 19 19.6H5C4.4 19.6 4 19.2 4 18.4Z", tri_mark((12, 13.4), 4.0, -90))
glyph("folder-key", "secrets folder", "M10.6 19.6H5C4.4 19.6 4 19.2 4 18.4C3.8 14 3.8 9.6 4 5.2C4 4.6 4.4 4.4 5 4.4H9.4L11.4 6.8H19C19.8 6.8 20 7.2 20 8V11", hexagon((14.6, 14.2), 2.4, 0.3), "M16.4 16C17.6 17.2 18.8 18.4 20.2 19.8", flag((18.2, 17.8), (20.2, 19.8), 2.2, 1))
glyph("hard-drive", "storage", "M3.6 13.6C4.8 10.8 5.8 8 7 5.2C7.2 4.8 7.6 4.6 8.2 4.6H15.8C16.4 4.6 16.8 4.8 17 5.2C18.2 8 19.2 10.8 20.4 13.6", "M3.6 13.6C3.4 15.4 3.4 17.2 3.6 18.8C3.6 19.4 4 19.6 4.6 19.6H19.4C20 19.6 20.4 19.4 20.4 18.8C20.6 17.2 20.6 15.4 20.4 13.6C14.8 13.4 9.2 13.4 3.6 13.6Z", tri_mark((7.6, 16.6), 2.8, 0))
glyph("archive", "archive", "M3.8 5C9.2 4.8 14.8 4.8 20.2 5C20.4 6.2 20.4 7.4 20.2 8.6C14.8 8.8 9.2 8.8 3.8 8.6C3.6 7.4 3.6 6.2 3.8 5Z", "M5.2 8.8C5 12.4 5 16 5.2 19.4C9.8 19.6 14.2 19.6 18.8 19.4C19 16 19 12.4 18.8 8.8", tri_mark((12, 14.1), 3.4, 90))
glyph("attach", "attach a file", "M19.4 11.6C16.8 14.2 14.2 16.8 11.8 19.2C10 21 7.2 21 5.4 19.2S3.6 14.6 5.4 12.8C8 10.2 10.6 7.6 13.2 5C14.4 3.8 16.4 3.8 17.6 5S18.8 8.2 17.6 9.4C15 12 12.4 14.6 9.8 17.2C9.2 17.8 8.2 17.8 7.6 17.2S7 15.6 7.6 15C9.8 12.8 12.2 10.4 14.4 8.2")

# Tools and agent
glyph("terminal", "shell command", "M4.4 7C6.2 8.6 8 10.2 9.8 12C8 13.8 6.2 15.4 4.4 17", "M12.4 17.6C14.6 17.6 16.8 17.6 19.4 17.6", flag((16.4, 17.6), (19.4, 17.6), 3.0, 1))
glyph("code", "code", "M8.4 7C6.8 8.6 5.2 10.2 3.6 12C5.2 13.8 6.8 15.4 8.4 17", "M15.6 7C17.2 8.6 18.8 10.2 20.4 12C18.8 13.8 17.2 15.4 15.6 17", "M13.6 4.6C12.6 9.6 11.6 14.6 10.4 19.4", flag((13.6, 4.6), (10.4, 19.4), 2.6))
glyph("tool", "tool call", "M14.4 6.4C14.6 9 16.6 10.6 19.2 10.4C19.6 10.4 20 10.2 20.2 10.2C19.8 11.6 19 12.6 17.8 13.2C16.4 13.8 14.8 13.8 13.6 13.2C11.6 15.2 9.6 17.2 7.6 19.2C6.8 20 5.6 20 4.8 19.2S4 17.2 4.8 16.4C6.8 14.4 8.8 12.4 10.8 10.4C10.2 9.2 10.2 7.6 10.8 6.2C11.4 5 12.4 4.2 13.8 3.8C13.8 4 13.6 4.4 13.6 4.8")
glyph("bug", "bug, debug", hexagon((12, 13.8), 5.4, 0.36), "M12 9C12 12.6 12 16 12 19.2", "M6.8 13.4C5.6 13.4 4.6 13.4 3.6 13.4M17.2 13.4C18.4 13.4 19.4 13.4 20.4 13.4M7.6 9.8C6.8 9 6 8.2 5 7.4M16.4 9.8C17.2 9 18 8.2 19 7.4M7.4 17.4C6.6 18.2 5.8 19 4.8 19.8M16.6 17.4C17.4 18.2 18.2 19 19.2 19.8", tri_mark((12, 5.4), 3.2, -90))
glyph("bot", "agent", "M5.4 8.6C9.8 8.4 14.2 8.4 18.6 8.6C19.4 8.6 19.6 9 19.6 9.8C19.8 12.6 19.8 15.6 19.6 18.4C19.6 19.2 19.4 19.6 18.6 19.6C14.2 19.8 9.8 19.8 5.4 19.6C4.6 19.6 4.4 19.2 4.4 18.4C4.2 15.6 4.2 12.6 4.4 9.8C4.4 9 4.6 8.6 5.4 8.6Z", "M12 8.6C12 7.6 12 6.6 12 5.6", tri_mark((12, 4.4), 3.0, -90), tri_mark((9, 13.8), 2.8, 90), tri_mark((15, 13.8), 2.8, 90), "M2.6 13.2V15.2M21.4 13.2V15.2")
glyph("cpu", "model, compute", "M6.2 6.2C10 6 14 6 17.8 6.2C18 10 18 14 17.8 17.8C14 18 10 18 6.2 17.8C6 14 6 10 6.2 6.2Z", "M9.4 2.8V6M14.6 2.8V6M9.4 18V21.2M14.6 18V21.2M2.8 9.4H6M2.8 14.6H6M18 9.4H21.2M18 14.6H21.2", tri_mark((12, 12), 4.4, -90))
glyph("brain", "memory", "M12 5.2C11 3.8 8.6 3.6 7.4 5C5.8 5 4.8 6.2 4.8 7.6C3.6 8.4 3.2 10.2 4 11.4C3 12.6 3.2 14.6 4.6 15.4C4.4 17 5.6 18.4 7.2 18.4C7.8 19.8 9.6 20.4 10.8 19.6C11.4 20 11.8 20.2 12 20.2V5.2Z", "M12 5.2C13 3.8 15.4 3.6 16.6 5C18.2 5 19.2 6.2 19.2 7.6C20.4 8.4 20.8 10.2 20 11.4C21 12.6 20.8 14.6 19.4 15.4C19.6 17 18.4 18.4 16.8 18.4C16.2 19.8 14.4 20.4 13.2 19.6C12.6 20 12.2 20.2 12 20.2", "M8.2 9.6C9 10.6 9 12 8.2 13", tri_mark((15.6, 11.3), 2.8, 180))
glyph("delegate", "delegate to a subagent", "M4 12C7.2 12 10.4 12 12.6 12", triangle((13, 12), 3.2, 0), "M16.4 5.2C19 6.6 20.6 9.2 20.6 12S19 17.4 16.4 18.8", flag((4, 12), (12.6, 12), 2.8, 1))
glyph("globe", "web", HEX, "M4.6 12C9.6 11.8 14.4 11.8 19.4 12", "M12 3.4C9.6 6 8.6 8.8 8.6 12S9.6 18 12 20.6C14.4 18 15.4 15.2 15.4 12S14.4 6 12 3.4")
glyph("monitor", "computer control", "M4.6 4.6C9.6 4.4 14.4 4.4 19.4 4.6C20.2 4.6 20.4 5 20.4 5.8C20.6 8.8 20.6 12 20.4 15C20.4 15.8 20.2 16.2 19.4 16.2C14.4 16.4 9.6 16.4 4.6 16.2C3.8 16.2 3.6 15.8 3.6 15C3.4 12 3.4 8.8 3.6 5.8C3.6 5 3.8 4.6 4.6 4.6Z", "M12 16.4C12 17.6 12 18.8 12 20", "M8.4 20C10.8 20 13.2 20 15.6 20", tri_mark((16.6, 8.6), 2.8, 0))
glyph("camera", "screen capture", "M4.6 7.2H7.6L9.2 4.8H14.8L16.4 7.2H19.4C20.2 7.2 20.6 7.6 20.6 8.4C20.8 11.8 20.8 15.2 20.6 18.6C20.6 19.4 20.2 19.8 19.4 19.8C14.4 20 9.6 20 4.6 19.8C3.8 19.8 3.4 19.4 3.4 18.6C3.2 15.2 3.2 11.8 3.4 8.4C3.4 7.6 3.8 7.2 4.6 7.2Z", hexagon((12, 13.4), 3.8, 0.32))
glyph("numbers", "spreadsheet", "M4.6 4.6C9.6 4.4 14.4 4.4 19.4 4.6C19.6 9.6 19.6 14.4 19.4 19.4C14.4 19.6 9.6 19.6 4.6 19.4C4.4 14.4 4.4 9.6 4.6 4.6Z", "M4.6 9.8C9.6 9.8 14.4 9.8 19.4 9.8", "M4.6 14.6C9.6 14.6 14.4 14.6 19.4 14.6", "M10 4.6C10 9.6 10 14.4 10 19.4", tri_mark((14.6, 7.2), 2.6, 0))
glyph("git-branch", "branch", "M7 7C7 10.6 7 14 7 17", tri_mark((7, 5.9), 3.8, -90), tri_mark((7, 18.1), 3.8, 90), tri_mark((17, 7.7), 3.8, -90), "M17 8.8C17 13.4 10.6 12.6 7.4 17")
glyph("rocket", "launch", "M14.4 4.6C16.6 3.6 18.8 3.4 20.2 3.6C20.4 5 20.2 7.2 19.2 9.4C17 11.6 14.8 13.8 12.6 16C11.2 14.6 9.8 13.2 8.4 11.8C10.4 9.4 12.4 7 14.4 4.6Z", "M9.6 10.4C8.4 10.4 7 10.6 5.8 10.8C5 11.6 4.2 12.4 3.6 13.2C5 13.4 6.4 13.8 7.8 14", "M13.6 14.4C13.6 15.6 13.4 17 13.2 18.2C12.4 19 11.6 19.8 10.8 20.4C10.6 19 10.2 17.6 10 16.2", "M7 17C6 17.8 5.4 19.2 5.4 20.6C6.8 20.6 8.2 20 9 19", tri_mark((15.6, 8.4), 3.0, -45))
glyph("puzzle", "extension", "M5 8.4H8.2C7.8 7.8 7.6 7.2 7.6 6.6C7.6 5.4 8.6 4.4 9.8 4.4S12 5.4 12 6.6C12 7.2 11.8 7.8 11.4 8.4H14.8V12C15.4 11.6 16 11.4 16.6 11.4C17.8 11.4 18.8 12.4 18.8 13.6S17.8 15.8 16.6 15.8C16 15.8 15.4 15.6 14.8 15.2V19.6H5Z")

# Messages, sharing and media
BUBBLE = "M6 4.6H18C19.2 4.6 19.8 5.2 19.8 6.4V14.8C19.8 16 19.2 16.6 18 16.6H10.4L5.6 20.2V16.6C4.8 16.6 4.2 16 4.2 14.8V6.4C4.2 5.2 4.8 4.6 6 4.6Z"
glyph("message-square", "chat, conversation", BUBBLE)
glyph("message-square-text", "conversation with messages", BUBBLE, "M8 9C10.6 9 13.4 9 16 9", "M8 12.4C9.8 12.4 11.6 12.4 13.4 12.4")
glyph("message-square-plus", "new conversation", BUBBLE, "M12 7.6C12 9.6 12 11.6 12 13.6", "M9 10.6C11 10.6 13 10.6 15 10.6")
glyph("file", "file", FILE, FOLD, tri_mark((12, 14.6), 3.6, -90))
glyph("folder", "folder", "M4 18.4C3.8 14 3.8 9.6 4 5.2C4 4.6 4.4 4.4 5 4.4H9.4L11.4 6.8H19C19.8 6.8 20 7.2 20 8C20.2 11.4 20.2 15 20 18.4C20 19.2 19.8 19.6 19 19.6H5C4.4 19.6 4 19.2 4 18.4Z", "M4 9.8C9.4 9.6 14.6 9.6 20 9.8")
glyph("calendar", "date", "M5.4 5.8C9.8 5.6 14.2 5.6 18.6 5.8C19.4 5.8 19.8 6.2 19.8 7C20 11 20 14.8 19.8 18.6C19.8 19.4 19.4 19.8 18.6 19.8C14.2 20 9.8 20 5.4 19.8C4.6 19.8 4.2 19.4 4.2 18.6C4 14.8 4 11 4.2 7C4.2 6.2 4.6 5.8 5.4 5.8Z", "M4.2 10C9.4 9.8 14.6 9.8 19.8 10", "M8.4 3.6V7.4M15.6 3.6V7.4", tri_mark((12, 14.9), 3.4, -90))


def link_loop(c):
    u, v = polar((0, 0), 1, -45), polar((0, 0), 1, 45)
    return soft_poly([(c[0] + a * 4.4 * u[0] + b * 2.5 * v[0], c[1] + a * 4.4 * u[1] + b * 2.5 * v[1]) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))], 0.45)


glyph("link", "link", link_loop((7.6, 16.4)), link_loop((16.4, 7.6)), "M9.8 14.2L14.2 9.8")
glyph("share", "share", "M8.1 10.8L15.9 6.8M8.1 13.2L15.9 17.2", tri_mark((6, 12), 4.4, 180), tri_mark((18, 5.6), 4.4, 0), tri_mark((18, 18.4), 4.4, 0))
glyph("activity", "activity, pulse", "M3.6 12H7.6L10 5.6L14 18.4L16.4 12H20.4", flag((3.6, 12), (7.6, 12), 2.6, 1))
glyph("star", "favourite", soft_poly([polar((12, 12.8), 9.2 if i % 2 == 0 else 3.9, -90 + 36 * i) for i in range(10)], 0.16))
glyph("keyboard", "keyboard shortcuts", "M4.6 6.2C9.6 6 14.4 6 19.4 6.2C20.2 6.2 20.6 6.6 20.6 7.4C20.8 10.4 20.8 13.6 20.6 16.6C20.6 17.4 20.2 17.8 19.4 17.8C14.4 18 9.6 18 4.6 17.8C3.8 17.8 3.4 17.4 3.4 16.6C3.2 13.6 3.2 10.4 3.4 7.4C3.4 6.6 3.8 6.2 4.6 6.2Z", "M7 9.8H7.8M10.6 9.8H11.4M14.2 9.8H15M17 9.8H17.2", "M8.4 14.2C10.8 14.2 13.2 14.2 15.6 14.2", flag((15.6, 14.2), (8.4, 14.2), 2.4, 1))
glyph("image", "image", "M5.4 4.4C9.8 4.2 14.2 4.2 18.6 4.4C19.4 4.4 19.8 4.8 19.8 5.6C20 9.8 20 14.2 19.8 18.4C19.8 19.2 19.4 19.6 18.6 19.6C14.2 19.8 9.8 19.8 5.4 19.6C4.6 19.6 4.2 19.2 4.2 18.4C4 14.2 4 9.8 4.2 5.6C4.2 4.8 4.6 4.4 5.4 4.4Z", "M4.4 17L9.6 11.6L13.4 15.4L15.6 13.2L19.6 17.2", tri_mark((15.4, 8.6), 3.0, -90))

# Resource and file types
glyph("app-window", "app window", "M5 4.8C9.6 4.6 14.4 4.6 19 4.8C19.8 4.8 20.2 5.2 20.2 6C20.4 10 20.4 14 20.2 18C20.2 18.8 19.8 19.2 19 19.2C14.4 19.4 9.6 19.4 5 19.2C4.2 19.2 3.8 18.8 3.8 18C3.6 14 3.6 10 3.8 6C3.8 5.2 4.2 4.8 5 4.8Z", "M3.8 9C9.2 8.8 14.8 8.8 20.2 9", tri_mark((6.8, 6.9), 2.0, 0), tri_mark((9.4, 6.9), 2.0, 0))
glyph("book-open", "documentation", "M12 6.6C9.8 5 7 4.6 3.6 5C3.4 9.4 3.4 13.8 3.6 18.2C7 17.8 9.8 18.2 12 19.6C14.2 18.2 17 17.8 20.4 18.2C20.6 13.8 20.6 9.4 20.4 5C17 4.6 14.2 5 12 6.6Z", "M12 6.6C12 11 12 15.2 12 19.6", tri_mark((16.4, 8.6), 2.8, 90))
glyph("database", "database", "M4.6 6.2C4.6 4.8 7.9 3.6 12 3.6S19.4 4.8 19.4 6.2 16.1 8.8 12 8.8 4.6 7.6 4.6 6.2Z", "M4.6 6.2C4.4 10 4.4 14 4.6 17.8C4.6 19.2 7.9 20.4 12 20.4S19.4 19.2 19.4 17.8C19.6 14 19.6 10 19.4 6.2", "M4.6 12C4.6 13.4 7.9 14.6 12 14.6S19.4 13.4 19.4 12", tri_mark((12, 17.4), 2.6, 90))
glyph("file-json", "JSON file", FILE, FOLD, "M10 11.6C9 11.6 8.6 12 8.6 12.8V13.6L7.8 14.6L8.6 15.6V16.4C8.6 17.2 9 17.6 10 17.6", "M14 11.6C15 11.6 15.4 12 15.4 12.8V13.6L16.2 14.6L15.4 15.6V16.4C15.4 17.2 15 17.6 14 17.6")
glyph("music", "audio file", hexagon((6.8, 17.4), 2.4, 0.3), hexagon((17.2, 15.4), 2.4, 0.3), "M8.88 16.2C8.88 12.6 8.88 9.2 8.88 5.8C12.4 5.2 15.8 4.4 19.28 3.8C19.28 7.2 19.28 10.8 19.28 14.2", flag((8.88, 5.8), (19.28, 3.8), 2.4, 1))
glyph("palette", "colours, theme", "M12 3.6C7.4 3.6 3.6 7.2 3.6 11.8C3.6 16.6 7.4 20.4 12 20.4C13.2 20.4 13.8 19.8 13.8 18.8C13.8 17.4 12.8 17 12.8 15.8C12.8 14.8 13.6 14 14.6 14H16.4C18.6 14 20.4 12.2 20.4 10C20.4 6.4 16.6 3.6 12 3.6Z", tri_mark((7.4, 12.4), 2.2, -90), tri_mark((8.8, 8), 2.2, -90), tri_mark((13.4, 6.8), 2.2, -90))
glyph("video", "video file", "M4.6 6.4C7.8 6.2 11 6.2 14.2 6.4C15 6.4 15.4 6.8 15.4 7.6C15.6 10.6 15.6 13.4 15.4 16.4C15.4 17.2 15 17.6 14.2 17.6C11 17.8 7.8 17.8 4.6 17.6C3.8 17.6 3.4 17.2 3.4 16.4C3.2 13.4 3.2 10.6 3.4 7.6C3.4 6.8 3.8 6.4 4.6 6.4Z", triangle((18.4, 12), 3.4, 180, 0.24))

ALIASES = {
    "X": "x", "XIcon": "x", "Close": "x",
    "Plus": "plus", "PlusIcon": "plus",
    "ChevronDown": "chevron-down", "ChevronDownIcon": "chevron-down",
    "ChevronUp": "chevron-up", "ChevronRight": "chevron-right", "ChevronLeft": "chevron-left",
    "ArrowUp": "arrow-up", "ArrowDown": "arrow-down", "ArrowLeft": "arrow-left",
    "Send": "send",
    "AlertTriangle": "alert-triangle", "AlertCircle": "alert-circle", "CircleAlert": "alert-circle",
    "Info": "info", "CircleIcon": "circle", "CircleDotDashed": "circle-dot-dashed",
    "Check": "check", "CheckCircle": "check-circle", "CheckCircle2": "check-circle",
    "Trash2": "trash", "TrashIcon": "trash",
    "Loader2": "loader", "LoaderCircle": "loader",
    "RefreshCw": "refresh", "RotateCcw": "rotate-ccw", "History": "history", "Clock": "clock",
    "ExternalLink": "external-link", "Search": "search", "Eye": "eye",
    "Download": "download", "Upload": "upload",
    "Settings": "settings", "Settings2": "settings", "Gear": "settings", "Cog": "settings",
    "Sliders": "sliders", "SlidersHorizontal": "sliders",
    "Play": "play", "Pause": "pause", "Square": "square",
    "LogIn": "log-in", "Edit": "edit", "Edit2": "edit", "Zap": "zap", "Save": "save",
    "Sparkles": "sparkles", "PictureInPicture2": "picture-in-picture", "Maximize2": "maximize",
    "Mic": "mic", "Microphone": "mic", "MicOff": "mic-off", "AudioLines": "audio-lines",
    "GitBranch": "git-branch",
    "FolderOpen": "folder-open", "FolderDot": "folder-dot", "FolderKey": "folder-key",
    "Bug": "bug", "Bot": "bot",
    "FileText": "file-text", "FilePlus": "file-plus", "FileEdit": "file-edit", "ScrollText": "scroll-text",
    "Rocket": "rocket", "Puzzle": "puzzle", "PowerOff": "power-off", "PanelLeft": "panel-left",
    "Moon": "moon", "Sun": "sun", "Lock": "lock", "Key": "key", "KeyRound": "key-round",
    "HardDrive": "hard-drive", "GripVertical": "grip-vertical", "Cpu": "cpu",
    "Copy": "copy", "Attach": "attach", "Terminal": "terminal",
    "Code2": "code", "CodeXml": "code", "Globe": "globe", "Monitor": "monitor", "Camera": "camera",
    "Brain": "brain", "Numbers": "numbers", "Delegate": "delegate", "Archive": "archive", "Tool": "tool",
    "Code": "code", "Wrench": "tool",
    "File": "file", "Folder": "folder", "Calendar": "calendar", "Link": "link", "Share2": "share",
    "MessageSquare": "message-square", "MessageSquareText": "message-square-text",
    "MessageSquarePlus": "message-square-plus", "Activity": "activity", "Star": "star",
    "Keyboard": "keyboard", "Image": "image",
    "AppWindow": "app-window", "BookOpen": "book-open", "Database": "database", "FileJson": "file-json",
    "Music": "music", "Palette": "palette", "Video": "video",
}


def main() -> None:
    missing = sorted({v for v in ALIASES.values() if v not in G})
    if missing:
        raise SystemExit(f"aliases point at missing glyphs: {missing}")
    data = {"grid": 24, "strokeWidth": STROKE, "glyphs": G, "aliases": ALIASES}
    OUT.write_text(json.dumps(data, indent=2) + "\n")
    print(f"wrote {len(G)} glyphs to {OUT.relative_to(OUT.parents[5])}")


if __name__ == "__main__":
    main()
