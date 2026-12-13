"""Shared helpers for the README SVG generator."""
import math

BG = "#060a13"
CYAN = "#00f5ff"
VIOLET = "#7b2fff"
PINK = "#ff2bd6"
GREEN = "#00ff88"
AMBER = "#ffb020"
TEXT = "#e6edf3"
MUTED = "#8b9bb4"

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace"


def f(x):
    """Compact float formatting."""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def fib_sphere(n):
    pts = []
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        y = 1 - (i / (n - 1)) * 2
        r = math.sqrt(1 - y * y)
        th = g * i
        pts.append((math.cos(th) * r, y, math.sin(th) * r))
    return pts


def rot(p, ay, ax=0.0, az=0.0):
    x, y, z = p
    # Y axis
    c, s = math.cos(ay), math.sin(ay)
    x, z = x * c + z * s, -x * s + z * c
    # X axis
    c, s = math.cos(ax), math.sin(ax)
    y, z = y * c - z * s, y * s + z * c
    # Z axis
    c, s = math.cos(az), math.sin(az)
    x, y = x * c - y * s, x * s + y * c
    return x, y, z


def project(p, cx, cy, scale, cam=3.2):
    x, y, z = p
    k = cam / (cam - z)
    return cx + x * scale * k, cy - y * scale * k, k


def vals(seq):
    return ";".join(f(v) for v in seq)


COPYRIGHT = "© 2026 Hidayat Ullah (github.com/Hidayatullahsattarkhail). All rights reserved. Not for reuse."


def svg_open(w, h, extra=""):
    return (f'<!-- {COPYRIGHT} -->\n<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" fill="none" {extra}>'
            f'<metadata>{COPYRIGHT}</metadata>')


def stars(rng, w, h, n, ymax=None, cls="tw"):
    ymax = ymax or h
    out = []
    for i in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, ymax)
        r = rng.choice([0.6, 0.8, 1.0, 1.3])
        d = rng.uniform(0, 4)
        out.append(f'<circle class="{cls}" cx="{f(x)}" cy="{f(y)}" r="{r}" '
                   f'style="animation-delay:-{d:.2f}s"/>')
    return "\n".join(out)
