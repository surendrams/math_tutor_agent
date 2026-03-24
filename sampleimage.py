"""
Generate an SVG for an SAT-style quadratic graph in vertex form (quadratic_vertex).

- Deterministic, no external deps
- Outputs crisp axes/grid/ticks + curve + vertex label

Edit the CONFIG section and run:
  python quadratic_vertex_svg.py
It will write: quadratic_vertex.svg
"""

from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import List, Tuple, Optional
import html

# -------------------------
# CONFIG (edit these)
# -------------------------
A = 1.0     # coefficient "a" in y = a(x-h)^2 + k
H = 1.0     # vertex x-coordinate "h"
K = -2.0    # vertex y-coordinate "k"

X_RANGE = (-6.0, 6.0)
Y_RANGE = (-10.0, 10.0)

SVG_WIDTH = 640
SVG_HEIGHT = 420
MARGIN = 50

SHOW_GRID = True
SHOW_TICKS = True
LABEL_VERTEX = True
LABEL_EQUATION = True

OUT_FILE = "quadratic_vertex.svg"


# -------------------------
# SVG builder (minimal)
# -------------------------
def esc(s: str) -> str:
    return html.escape(s, quote=True)

@dataclass
class SvgDoc:
    width: int
    height: int
    viewbox: str

    def __post_init__(self):
        self.parts: List[str] = []
        self.parts.append(
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{self.width}" height="{self.height}" viewBox="{esc(self.viewbox)}">'
        )

    def defs_style(self, css: str) -> None:
        self.parts.append("<defs>")
        self.parts.append("<style>")
        self.parts.append(css)
        self.parts.append("</style>")
        self.parts.append("</defs>")

    def rect(self, x, y, w, h, klass=None, fill=None, stroke=None, sw=None, rx=None):
        attrs = []
        attrs.append(f'x="{x:.3f}"'); attrs.append(f'y="{y:.3f}"')
        attrs.append(f'width="{w:.3f}"'); attrs.append(f'height="{h:.3f}"')
        if klass: attrs.append(f'class="{esc(klass)}"')
        if fill: attrs.append(f'fill="{esc(fill)}"')
        if stroke: attrs.append(f'stroke="{esc(stroke)}"')
        if sw is not None: attrs.append(f'stroke-width="{sw:.3f}"')
        if rx is not None: attrs.append(f'rx="{rx:.3f}"')
        self.parts.append("<rect " + " ".join(attrs) + " />")

    def line(self, x1, y1, x2, y2, klass=None, stroke=None, sw=None):
        attrs = [f'x1="{x1:.3f}"', f'y1="{y1:.3f}"', f'x2="{x2:.3f}"', f'y2="{y2:.3f}"']
        if klass: attrs.append(f'class="{esc(klass)}"')
        if stroke: attrs.append(f'stroke="{esc(stroke)}"')
        if sw is not None: attrs.append(f'stroke-width="{sw:.3f}"')
        self.parts.append("<line " + " ".join(attrs) + " />")

    def circle(self, cx, cy, r, klass=None, fill=None, stroke=None, sw=None):
        attrs = [f'cx="{cx:.3f}"', f'cy="{cy:.3f}"', f'r="{r:.3f}"']
        if klass: attrs.append(f'class="{esc(klass)}"')
        if fill: attrs.append(f'fill="{esc(fill)}"')
        if stroke: attrs.append(f'stroke="{esc(stroke)}"')
        if sw is not None: attrs.append(f'stroke-width="{sw:.3f}"')
        self.parts.append("<circle " + " ".join(attrs) + " />")

    def path(self, d: str, klass=None, fill=None, stroke=None, sw=None):
        attrs = [f'd="{esc(d)}"']
        if klass: attrs.append(f'class="{esc(klass)}"')
        if fill: attrs.append(f'fill="{esc(fill)}"')
        if stroke: attrs.append(f'stroke="{esc(stroke)}"')
        if sw is not None: attrs.append(f'stroke-width="{sw:.3f}"')
        self.parts.append("<path " + " ".join(attrs) + " />")

    def text(self, x, y, txt: str, klass=None, anchor=None):
        attrs = [f'x="{x:.3f}"', f'y="{y:.3f}"']
        if klass: attrs.append(f'class="{esc(klass)}"')
        if anchor: attrs.append(f'text-anchor="{esc(anchor)}"')
        self.parts.append("<text " + " ".join(attrs) + ">" + esc(txt) + "</text>")

    def close(self) -> None:
        self.parts.append("</svg>")

    def render(self) -> str:
        self.close()
        return "\n".join(self.parts)


# -------------------------
# Math + coordinate mapping
# -------------------------
def quad(x: float, a: float, h: float, k: float) -> float:
    return a * (x - h) ** 2 + k

@dataclass
class PlotTransform:
    x_min: float
    x_max: float
    y_min: float
    y_max: float
    px_left: float
    px_top: float
    px_right: float
    px_bottom: float

    def x_to_px(self, x: float) -> float:
        t = (x - self.x_min) / (self.x_max - self.x_min)
        return self.px_left + t * (self.px_right - self.px_left)

    def y_to_px(self, y: float) -> float:
        # SVG y grows downwards
        t = (y - self.y_min) / (self.y_max - self.y_min)
        return self.px_bottom - t * (self.px_bottom - self.px_top)

def nice_ticks(lo: float, hi: float) -> List[int]:
    # Simple integer ticks within range
    start = int(lo) if lo.is_integer() else int(lo) + 1
    end = int(hi) if hi.is_integer() else int(hi)
    return list(range(start, end + 1))

def build_polyline_path(points: List[Tuple[float, float]]) -> str:
    if not points:
        return ""
    cmds = [f"M {points[0][0]:.3f} {points[0][1]:.3f}"]
    for x, y in points[1:]:
        cmds.append(f"L {x:.3f} {y:.3f}")
    return " ".join(cmds)


# -------------------------
# SVG render: quadratic_vertex
# -------------------------
def render_quadratic_vertex_svg(
    a: float,
    h: float,
    k: float,
    x_range: Tuple[float, float],
    y_range: Tuple[float, float],
    width: int,
    height: int,
    margin: int,
    show_grid: bool,
    show_ticks: bool,
    label_vertex: bool,
    label_equation: bool,
) -> str:
    x_min, x_max = x_range
    y_min, y_max = y_range
    if x_min >= x_max or y_min >= y_max:
        raise ValueError("Invalid ranges")

    tf = PlotTransform(
        x_min=x_min, x_max=x_max, y_min=y_min, y_max=y_max,
        px_left=margin, px_top=margin,
        px_right=width - margin, px_bottom=height - margin
    )

    doc = SvgDoc(width=width, height=height, viewbox=f"0 0 {width} {height}")
    doc.defs_style("""
      .bg { fill: #fff; }
      .frame { stroke: #111; stroke-width: 1.5; fill: none; }
      .grid { stroke: #ddd; stroke-width: 1; }
      .axis { stroke: #111; stroke-width: 2; }
      .tick { stroke: #111; stroke-width: 1.5; }
      .label { font: 14px Arial, sans-serif; fill: #111; }
      .small { font: 12px Arial, sans-serif; fill: #111; }
      .curve { stroke: #0b5; stroke-width: 3; fill: none; }
      .vertex { fill: #e11; stroke: #111; stroke-width: 1.5; }
      .callout { fill: #fff; stroke: #111; stroke-width: 1.2; }
    """)

    # Background
    doc.rect(0, 0, width, height, klass="bg")
    # Plot frame
    plot_w = (width - 2 * margin)
    plot_h = (height - 2 * margin)
    doc.rect(margin, margin, plot_w, plot_h, klass="frame")

    # Grid
    if show_grid:
        for xt in nice_ticks(x_min, x_max):
            xpx = tf.x_to_px(float(xt))
            doc.line(xpx, tf.px_top, xpx, tf.px_bottom, klass="grid")
        for yt in nice_ticks(y_min, y_max):
            ypx = tf.y_to_px(float(yt))
            doc.line(tf.px_left, ypx, tf.px_right, ypx, klass="grid")

    # Axes (if 0 is within range)
    if x_min <= 0 <= x_max:
        x0 = tf.x_to_px(0.0)
        doc.line(x0, tf.px_top, x0, tf.px_bottom, klass="axis")
    if y_min <= 0 <= y_max:
        y0 = tf.y_to_px(0.0)
        doc.line(tf.px_left, y0, tf.px_right, y0, klass="axis")

    # Ticks + labels
    if show_ticks:
        # x ticks on y=0 axis if present else bottom
        base_y = tf.y_to_px(0.0) if (y_min <= 0 <= y_max) else tf.px_bottom
        for xt in nice_ticks(x_min, x_max):
            xpx = tf.x_to_px(float(xt))
            doc.line(xpx, base_y - 5, xpx, base_y + 5, klass="tick")
            doc.text(xpx, base_y + 18, str(xt), klass="small", anchor="middle")

        # y ticks on x=0 axis if present else left
        base_x = tf.x_to_px(0.0) if (x_min <= 0 <= x_max) else tf.px_left
        for yt in nice_ticks(y_min, y_max):
            ypx = tf.y_to_px(float(yt))
            doc.line(base_x - 5, ypx, base_x + 5, ypx, klass="tick")
            # keep labels slightly left of axis
            doc.text(base_x - 10, ypx + 4, str(yt), klass="small", anchor="end")

        # axis letters
        doc.text(tf.px_right + 10, tf.y_to_px(0.0) - 8 if (y_min <= 0 <= y_max) else tf.px_bottom - 8, "x", klass="label")
        doc.text(tf.x_to_px(0.0) + 8 if (x_min <= 0 <= x_max) else tf.px_left + 8, tf.px_top - 10, "y", klass="label")

    # Curve sampling (dense, deterministic)
    samples = 900
    xs = [x_min + (x_max - x_min) * i / (samples - 1) for i in range(samples)]
    pts: List[Tuple[float, float]] = []
    for x in xs:
        y = quad(x, a, h, k)
        if not isfinite(y):
            continue
        # Clip to y-range (skip points far outside for cleaner path)
        if y < y_min - 5 * (y_max - y_min) or y > y_max + 5 * (y_max - y_min):
            continue
        pts.append((tf.x_to_px(x), tf.y_to_px(y)))

    d = build_polyline_path(pts)
    if d:
        doc.path(d, klass="curve")

    # Vertex marker + label
    vx, vy = h, k
    if x_min <= vx <= x_max and y_min <= vy <= y_max:
        vpx, vpy = tf.x_to_px(vx), tf.y_to_px(vy)
        doc.circle(vpx, vpy, 5.5, klass="vertex")

        if label_vertex:
            label = f"V({vx:g}, {vy:g})"
            # callout box near vertex
            box_w, box_h = 110, 26
            bx, by = vpx + 12, vpy - (box_h + 10)
            # keep inside plot bounds roughly
            if bx + box_w > tf.px_right:
                bx = vpx - (box_w + 12)
            if by < tf.px_top:
                by = vpy + 12
            doc.rect(bx, by, box_w, box_h, klass="callout", rx=6)
            doc.text(bx + 10, by + 18, label, klass="small")

    # Equation label (top-right)
    if label_equation:
        eq = f"y = {a:g}(x - {h:g})² + {k:g}"
        doc.text(tf.px_right - 5, tf.px_top - 12, eq, klass="label", anchor="end")

    return doc.render()


def main() -> None:
    svg = render_quadratic_vertex_svg(
        a=A, h=H, k=K,
        x_range=X_RANGE, y_range=Y_RANGE,
        width=SVG_WIDTH, height=SVG_HEIGHT, margin=MARGIN,
        show_grid=SHOW_GRID, show_ticks=SHOW_TICKS,
        label_vertex=LABEL_VERTEX, label_equation=LABEL_EQUATION,
    )
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {OUT_FILE}")


if __name__ == "__main__":
    main()