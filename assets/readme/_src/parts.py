"""Shared building blocks: panel surfaces, glyph rendering, small utilities."""
from __future__ import annotations

from kit import Doc, Theme, lin_grad, n

# --------------------------------------------------------------------------
# panel surfaces
# --------------------------------------------------------------------------


def surface_defs(doc: Doc, T: Theme, w: float, h: float, prefix: str = "s") -> None:
    """Panel fill gradient + hairline gradient (top edge catches light)."""
    if T.mode == "dark":
        fill = [(0, "#151B25"), (1, "#0E1218")]
        edge = [(0, "#394457"), (0.45, "#232A37"), (1, "#1B212C")]
    else:
        fill = [(0, "#FFFFFF"), (1, "#F1F5FA")]
        edge = [(0, "#B4C0D3"), (0.45, "#D6DDE8"), (1, "#CAD4E2")]
    doc.add_def(lin_grad(f"{prefix}f", fill, 0, 0, 0, 1))
    doc.add_def(lin_grad(f"{prefix}e", edge, 0, 0, 1, 1))


def panel(w: float, h: float, r: float, prefix: str = "s", x: float = 0, y: float = 0) -> str:
    return (
        f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="url(#{prefix}f)"/>'
        f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="{n(r - .5)}" '
        f'stroke="url(#{prefix}e)"/>'
    )


def eyebrow_color(T: Theme) -> str:
    return T.blue2 if T.mode == "dark" else T.blue


# --------------------------------------------------------------------------
# glyph rendering (line icons drawn on a square grid)
# --------------------------------------------------------------------------

# Each element is (shape, accent). `shape` is either raw path data, or a
# shorthand: "c cx,cy,r" circle, "e cx,cy,rx,ry[,rot]" ellipse,
# "r x,y,w,h,rx" rect.


def _shape_markup(shape: str, extra: str) -> str:
    kind, _, rest = shape.partition(" ")
    if kind == "c":
        cx, cy, r = rest.split(",")
        return f'<circle cx="{cx}" cy="{cy}" r="{r}"{extra}/>'
    if kind == "e":
        parts = rest.split(",")
        cx, cy, rx, ry = parts[:4]
        rot = f' transform="rotate({parts[4]} {cx} {cy})"' if len(parts) > 4 else ""
        return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{rot}{extra}/>'
    if kind == "r":
        x, y, w, h, rx = rest.split(",")
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"{extra}/>'
    return f'<path d="{shape}"{extra}/>'


def glyph_markup(
    doc: Doc,
    T: Theme,
    elements: list[tuple[str, int]],
    *,
    grid: float,
    stroke_w: float,
    gid: str,
    draw: bool = False,
    delay: float = 0.0,
    shimmer: bool = False,
    main: str | None = None,
) -> str:
    """Line-icon markup in grid coordinates (wrap in a transform to place it)."""
    doc.add_def(lin_grad(gid, T.sig, 0, 0, grid, grid, user=True))
    main = main or T.text
    out: list[str] = []
    for i, (shape, accent) in enumerate(elements):
        cls = []
        if draw:
            cls.append("dr")
        if accent and shimmer:
            cls.append("sh")
        style = f' style="animation-delay:{n(delay + i * 0.07)}s"' if draw else ""
        extra = (
            f' stroke="{"url(#" + gid + ")" if accent else main}"'
            + (f' class="{" ".join(cls)}"' if cls else "")
            + (' pathLength="1"' if draw else "")
            + style
        )
        out.append(_shape_markup(shape, extra))
    return (
        f'<g fill="none" stroke-width="{n(stroke_w)}" stroke-linecap="round" stroke-linejoin="round">'
        + "".join(out)
        + "</g>"
    )


GLYPH_CSS = (
    ".dr{stroke-dasharray:1;animation:draw 1.1s cubic-bezier(.3,.6,.2,1) backwards}"
    "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
)

SHIMMER_CSS = (
    ".sh{animation:shine 7s ease-in-out infinite}"
    "@keyframes shine{0%,70%,100%{opacity:1}82%{opacity:.45}}"
)

# ------------------------------------------------------------------ icons --
# 24-grid list/indicator icons (stroke 1.75-2)

ICONS_24: dict[str, list[tuple[str, int]]] = {
    "globe": [("c 12,12,9", 0), ("e 12,12,4,9", 1), ("M3 12H21", 0)],
    "stack": [("M4 6L12 20L20 6", 0), ("M8.2 6L12 12.8L15.8 6", 1)],
    "gauge": [("M4.6 17.2A8.6 8.6 0 1 1 19.4 17.2", 0), ("M12 13.4L15.8 9", 1), ("c 12,13.6,1.4", 1)],
    "shield": [
        ("M12 3L19.5 6V11.5C19.5 16 16.5 19.5 12 21C7.5 19.5 4.5 16 4.5 11.5V6Z", 0),
        ("M8.8 12L11 14.2L15.4 9.6", 1),
    ],
    "tenants": [("r 4,4,7,7,2", 0), ("r 13,4,7,7,2", 0), ("r 4,13,7,7,2", 0), ("r 13,13,7,7,2", 1)],
    "route": [
        ("c 5,18,2", 0),
        ("c 19,18,2", 0),
        ("c 12,6,2", 1),
        ("M6.2 16.2C7.6 12 9.2 9.4 10.6 7.6", 0),
        ("M13.4 7.6C14.8 9.4 16.4 12 17.8 16.2", 0),
    ],
    "stopwatch": [
        ("c 12,13.6,7.4", 0),
        ("M12 13.6V9.6", 1),
        ("M9.6 3H14.4", 0),
        ("M12 3V6.2", 0),
        ("M18.2 6.6L16.8 8", 0),
    ],
    "package": [
        ("M12 3L20 7.5V16.5L12 21L4 16.5V7.5Z", 0),
        ("M4 7.5L12 12L20 7.5", 0),
        ("M12 12V21", 1),
    ],
    "spark": [
        ("M11 3C11.7 8.4 13.2 10 20 12C13.2 14 11.7 15.6 11 21C10.3 15.6 8.8 14 2 12C8.8 10 10.3 8.4 11 3Z", 0),
        ("M19.5 3.5V8M17.25 5.75H21.75", 1),
    ],
    "briefcase": [
        ("r 3,7.5,18,12.5,3", 0),
        ("M9 7.5V6C9 5 9.8 4.5 10.8 4.5H13.2C14.2 4.5 15 5 15 6V7.5", 0),
        ("M3 13H21", 0),
        ("M10.5 12V14.6H13.5V12", 1),
    ],
    "calendar": [("r 3.5,5.5,17,15,3", 0), ("M3.5 10.5H20.5", 0), ("M8 3.5V7.5M16 3.5V7.5", 0), ("c 12,15.5,1.7", 1)],
    "folder": [
        ("M3.5 7.5C3.5 6.4 4.4 5.5 5.5 5.5H9.3C9.8 5.5 10.2 5.7 10.5 6.1L11.6 7.5H18.5C19.6 7.5 20.5 8.4 20.5 9.5V17.5C20.5 18.6 19.6 19.5 18.5 19.5H5.5C4.4 19.5 3.5 18.6 3.5 17.5Z", 0),
        ("M3.5 11.5H20.5", 1),
    ],
    "arrow-up-right": [("M7 17L17 7", 1), ("M8.5 7H17V15.5", 0)],
    "pen": [("M12 3L18.5 10.5L15.5 21H8.5L5.5 10.5Z", 0), ("M12 3V12", 0), ("c 12,13.6,1.9", 1)],
    "check": [("c 12,12,9", 0), ("M8 12.4L11 15.4L16.4 9.4", 1)],
    "deploy": [("M5 20H19", 0), ("M12 17V5", 1), ("M6.8 10.2L12 5L17.2 10.2", 1)],
    "link": [
        ("M10 14A4 4 0 0 0 15.7 14.3L18.7 11.3A4 4 0 0 0 13 5.6L11.6 7", 0),
        ("M14 10A4 4 0 0 0 8.3 9.7L5.3 12.7A4 4 0 0 0 11 18.4L12.4 17", 1),
    ],
    "mail": [("r 3,5.5,18,13,3", 0), ("M3.8 7.5L12 13.2L20.2 7.5", 1)],
}
