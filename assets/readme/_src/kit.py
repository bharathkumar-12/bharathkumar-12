"""Meridian README kit: tokens, text-to-path typography and SVG helpers.

Everything the generator draws goes through this module so the palette,
type scale and animation conventions stay in one place.
"""
from __future__ import annotations

import io
import math
import os
from dataclasses import dataclass
from html import escape

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

# --------------------------------------------------------------------------
# numbers
# --------------------------------------------------------------------------


def n(v: float, nd: int = 2) -> str:
    """Compact number formatting for SVG output."""
    s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def lum(hexcolor: str) -> float:
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))

    def f(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a: str, b: str) -> float:
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def mix(a: str, b: str, t: float) -> str:
    """Linear mix of two #rrggbb colours (t=0 -> a, t=1 -> b)."""
    a, b = a.lstrip("#"), b.lstrip("#")
    out = "#"
    for i in (0, 2, 4):
        x = int(a[i : i + 2], 16)
        y = int(b[i : i + 2], 16)
        out += f"{round(x + (y - x) * t):02x}"
    return out


# --------------------------------------------------------------------------
# tokens
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Theme:
    mode: str  # "dark" | "light"
    page: str  # what GitHub paints behind the image (used for QA only)
    ink: str  # deepest surface
    panel: str  # card surface
    raised: str  # raised surface / chip fill
    line: str  # hairline
    line2: str  # stronger hairline
    text: str
    text2: str
    text3: str
    blue: str
    blue2: str
    teal: str
    mint: str
    mint_text: str  # mint variant that is legible as text on `panel`
    glow_a: float  # glow opacity (blue)
    glow_b: float  # glow opacity (mint)
    grid: float  # dot-grid opacity
    on_accent: str  # text on a solid accent fill

    @property
    def sig(self) -> list[tuple[float, str]]:
        """The signal gradient: blue -> teal -> mint."""
        return [(0, self.blue), (0.52, self.teal), (1, self.mint)]


DARK = Theme(
    mode="dark",
    page="#0D1117",
    ink="#0B0D11",
    panel="#10141B",
    raised="#171B24",
    line="#232A37",
    line2="#2F3849",
    text="#EFF0F3",
    text2="#B4BAC8",
    text3="#8E95A8",
    blue="#60A5FF",
    blue2="#8CC3FF",
    teal="#2CCBD2",
    mint="#00DC82",
    mint_text="#00DC82",
    glow_a=0.17,
    glow_b=0.11,
    grid=0.10,
    on_accent="#06210F",
)

LIGHT = Theme(
    mode="light",
    page="#FFFFFF",
    ink="#F7F9FC",
    panel="#F7F9FC",
    raised="#EDF2F9",
    line="#D6DDE8",
    line2="#BAC6D8",
    text="#0F1522",
    text2="#3A455A",
    text3="#586379",
    blue="#195FBE",
    blue2="#2F7BE0",
    teal="#0B8696",
    mint="#00875A",
    mint_text="#00704A",
    glow_a=0.13,
    glow_b=0.10,
    grid=0.12,
    on_accent="#FFFFFF",
)

THEMES = {"dark": DARK, "light": LIGHT}

# --------------------------------------------------------------------------
# typography: shape with HarfBuzz, draw outlines with fontTools
# --------------------------------------------------------------------------

# Fonts are not committed. Point MERIDIAN_FONTS at a folder laid out like
#   <dir>/space-grotesk/package/files/space-grotesk-latin-600-normal.woff2
#   <dir>/jetbrains-mono/package/files/jetbrains-mono-latin-500-normal.woff2
# (what `npm pack @fontsource/<family>` extracts to). See ../DESIGN.md.
FONT_DIR = os.environ.get(
    "MERIDIAN_FONTS",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts"),
)


def _font_path(family: str, weight: int) -> str:
    return os.path.join(
        FONT_DIR, family, "package", "files", f"{family}-latin-{weight}-normal.woff2"
    )



class RelPen(BasePen):
    """Pen that writes compact relative SVG path data in font units."""

    def __init__(self, glyph_set):
        super().__init__(glyph_set)
        self.tokens: list[tuple[str, list[int]]] = []
        self.cur = (0, 0)
        self.start = (0, 0)

    def _emit(self, cmd: str, nums: list[int]) -> None:
        self.tokens.append((cmd, nums))

    def _moveTo(self, pt):
        self._emit("m", [pt[0] - self.cur[0], pt[1] - self.cur[1]])
        self.cur = self.start = pt

    def _lineTo(self, pt):
        dx, dy = pt[0] - self.cur[0], pt[1] - self.cur[1]
        if dy == 0:
            self._emit("h", [dx])
        elif dx == 0:
            self._emit("v", [dy])
        else:
            self._emit("l", [dx, dy])
        self.cur = pt

    def _qCurveToOne(self, p1, p2):
        cx, cy = self.cur
        self._emit("q", [p1[0] - cx, p1[1] - cy, p2[0] - cx, p2[1] - cy])
        self.cur = p2

    def _curveToOne(self, p1, p2, p3):
        cx, cy = self.cur
        self._emit("c", [p1[0] - cx, p1[1] - cy, p2[0] - cx, p2[1] - cy, p3[0] - cx, p3[1] - cy])
        self.cur = p3

    def _closePath(self):
        self._emit("z", [])
        self.cur = self.start

    def _endPath(self):
        pass

    def data(self) -> str:
        out: list[str] = []
        prev = None
        for cmd, nums in self.tokens:
            new_cmd = cmd != prev or cmd in ("m", "z")
            if new_cmd:
                out.append(cmd)
            for k, v in enumerate(nums):
                t = str(int(round(v)))
                sep = "" if (k == 0 and new_cmd) or t.startswith("-") else " "
                out.append(sep + t)
            prev = cmd
        return "".join(out)


class Face:
    """One static font: shaping + outline extraction."""

    def __init__(self, path: str):
        tt = TTFont(path)
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(data))
        self.gs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob(data)))
        self.cap = getattr(self.tt["OS/2"], "sCapHeight", 0) / self.upem or 0.7
        self._cache: dict[str, str] = {}

    def _shape(self, text: str, features: dict | None = None):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        hb.shape(self.hb, b, features or {"kern": True, "liga": False, "calt": False})
        order = self.tt.getGlyphOrder()
        return [
            (order[i.codepoint], p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(b.glyph_infos, b.glyph_positions)
        ]


    def glyph_d(self, name: str) -> str:
        """Compact relative path (font units, y up) for one glyph; '' if empty."""
        if name not in self._cache:
            pen = RelPen(self.gs)
            self.gs[name].draw(pen)
            self._cache[name] = pen.data()
        return self._cache[name]

    def shape(self, text: str):
        return self._shape(text)

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        g = self._shape(text)
        w = sum(a for _, a, _, _ in g) * size / self.upem
        return w + tracking * size * max(len(g) - 1, 0)

    def d(
        self,
        text: str,
        size: float,
        x: float = 0.0,
        y: float = 0.0,
        anchor: str = "start",
        tracking: float = 0.0,
    ) -> str:
        """SVG path data for `text` with its baseline at y."""
        glyphs = self._shape(text)
        s = size / self.upem
        total = sum(a for _, a, _, _ in glyphs) * s + tracking * size * max(len(glyphs) - 1, 0)
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        out: list[str] = []
        pen_x = x
        for name, adv, xo, yo in glyphs:
            pen = SVGPathPen(self.gs, ntos=lambda v: n(v, 2))
            tp = TransformPen(pen, (s, 0, 0, -s, pen_x + xo * s, y - yo * s))
            self.gs[name].draw(tp)
            cmd = pen.getCommands()
            if cmd:
                out.append(cmd)
            pen_x += adv * s + tracking * size
        return "".join(out)


_faces: dict[tuple[str, int], Face] = {}


def face(family: str, weight: int) -> Face:
    key = (family, weight)
    if key not in _faces:
        _faces[key] = Face(_font_path(family, weight))
    return _faces[key]


def display(weight: int = 600) -> Face:
    return face("space-grotesk", weight)


def mono(weight: int = 500) -> Face:
    return face("jetbrains-mono", weight)


def wrap(f: Face, text: str, size: float, max_w: float, tracking: float = 0.0) -> list[str]:
    """Greedy word wrap using real glyph metrics."""
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if f.width(trial, size, tracking) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------------
# svg helpers
# --------------------------------------------------------------------------

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def lin_grad(
    gid: str,
    stops: list[tuple[float, str]],
    x1: float = 0,
    y1: float = 0,
    x2: float = 1,
    y2: float = 0,
    user: bool = False,
    opacity: list[float] | None = None,
) -> str:
    units = ' gradientUnits="userSpaceOnUse"' if user else ""
    st = []
    for i, (o, c) in enumerate(stops):
        so = f' stop-opacity="{n(opacity[i])}"' if opacity else ""
        st.append(f'<stop offset="{n(o)}" stop-color="{c}"{so}/>')
    return (
        f'<linearGradient id="{gid}"{units} x1="{n(x1)}" y1="{n(y1)}" '
        f'x2="{n(x2)}" y2="{n(y2)}">{"".join(st)}</linearGradient>'
    )


def rad_grad(
    gid: str,
    stops: list[tuple[float, str, float]],
    cx: float = 0.5,
    cy: float = 0.5,
    r: float = 0.5,
    user: bool = False,
) -> str:
    units = ' gradientUnits="userSpaceOnUse"' if user else ""
    st = "".join(
        f'<stop offset="{n(o)}" stop-color="{c}" stop-opacity="{n(a)}"/>' for o, c, a in stops
    )
    return (
        f'<radialGradient id="{gid}"{units} cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}">{st}</radialGradient>'
    )


def svg_doc(
    w: float,
    h: float,
    body: str,
    *,
    title: str,
    desc: str,
    defs: str = "",
    css: str = "",
    extra_root: str = "",
) -> str:
    style = ""
    if css:
        style = f"<style>{css}{REDUCED if '@keyframes' in css else ''}</style>"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(w)}" height="{n(h)}" '
        f'viewBox="0 0 {n(w)} {n(h)}" role="img" aria-labelledby="t d"{extra_root}>'
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
        f"{('<defs>' + defs + '</defs>') if defs else ''}{style}\n{body}\n</svg>\n"
    )


def circle_ticks(r: float, count: int, length: float, width: float) -> tuple[float, float, float]:
    """Dash values that turn a stroked circle into `count` radial ticks."""
    circ = 2 * math.pi * r
    period = circ / count
    return length, width, period - width


def arc(r: float, a0: float, a1: float) -> str:
    """Circular arc path (degrees, clockwise from +x, y down) centred on origin."""
    x0, y0 = r * math.cos(math.radians(a0)), r * math.sin(math.radians(a0))
    x1, y1 = r * math.cos(math.radians(a1)), r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 {large} 1 {n(x1)} {n(y1)}"


def pol(r: float, a: float) -> tuple[float, float]:
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


class Doc:
    """Accumulates defs / css / glyph outlines for one SVG document."""

    def __init__(self, w: float, h: float, title: str, desc: str):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.defs: list[str] = []
        self.css: list[str] = []
        self._glyph_ids: dict[tuple[int, str], str] = {}
        self._glyph_defs: list[str] = []
        self._uid = 0

    def uid(self, prefix: str = "x") -> str:
        self._uid += 1
        return f"{prefix}{self._uid}"

    def add_def(self, s: str) -> None:
        if s:
            self.defs.append(s)

    def add_css(self, s: str) -> None:
        if s:
            self.css.append(s)

    def _glyph(self, f: Face, name: str) -> str | None:
        d = f.glyph_d(name)
        if not d:
            return None
        key = (id(f), name)
        if key not in self._glyph_ids:
            gid = f"g{len(self._glyph_ids)}"
            self._glyph_ids[key] = gid
            self._glyph_defs.append(f'<path id="{gid}" d="{d}"/>')
        return self._glyph_ids[key]

    def text(
        self,
        f: Face,
        text: str,
        size: float,
        x: float,
        y: float,
        fill: str,
        *,
        anchor: str = "start",
        tracking: float = 0.0,
        grad: tuple[list[tuple[float, str]], float, float] | None = None,
        attrs: str = "",
    ) -> str:
        """Outlined text. Baseline at y. `grad` = (stops, x1, x2) in user space."""
        s = size / f.upem
        glyphs = f.shape(text)
        trk = tracking * f.upem
        total_u = sum(a for _, a, _, _ in glyphs) + trk * max(len(glyphs) - 1, 0)
        x0 = x - (total_u * s / 2 if anchor == "middle" else total_u * s if anchor == "end" else 0)
        uses: list[str] = []
        pen = 0.0
        for name, adv, xo, yo in glyphs:
            gid = self._glyph(f, name)
            if gid:
                px = round(pen + xo)
                ax = f' x="{px}"' if px else ""
                ay = f' y="{round(yo)}"' if yo else ""
                uses.append(f'<use href="#{gid}"{ax}{ay}/>')
            pen += adv + trk
        if grad:
            # <use> shifts the user space per glyph, which breaks userSpaceOnUse paint,
            # so gradient text is a gradient-filled rect clipped by the glyph outlines.
            stops, gx1, gx2 = grad
            gid, cid = self.uid("tg"), self.uid("tc")
            self.add_def(lin_grad(gid, stops, gx1, 0, gx2, 0, user=True))
            self.add_def(
                f'<clipPath id="{cid}" transform="translate({n(x0)} {n(y)}) scale({n(s, 5)} {n(-s, 5)})">'
                + "".join(uses)
                + "</clipPath>"
            )
            return (
                f'<rect x="{n(x0)}" y="{n(y - size)}" width="{n(total_u * s)}" height="{n(size * 1.4)}" '
                f'fill="url(#{gid})" clip-path="url(#{cid})"{attrs}/>'
            )
        return (
            f'<g transform="translate({n(x0)} {n(y)}) scale({n(s, 5)} {n(-s, 5)})" fill="{fill}"{attrs}>'
            + "".join(uses)
            + "</g>"
        )

    def render(self, body: str) -> str:
        css = "".join(self.css)
        defs = "".join(self._glyph_defs) + "".join(self.defs)
        style = f"<style>{css}{REDUCED if '@keyframes' in css else ''}</style>" if css else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(self.w)}" height="{n(self.h)}" '
            f'viewBox="0 0 {n(self.w)} {n(self.h)}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
            f"{('<defs>' + defs + '</defs>') if defs else ''}{style}\n{body}\n</svg>\n"
        )


# --------------------------------------------------------------------------
# rich text: **emphasis** markers, greedy wrapping with real glyph metrics
# --------------------------------------------------------------------------

import re  # noqa: E402


def rich_lines(f: Face, text: str, size: float, max_w: float, tracking: float = 0.0, balance: bool = False):
    """Wrap text containing **emphasis** markers.

    Returns a list of lines; each line is a list of (segment_text, emphasised, x_offset).
    """
    words: list[list[tuple[str, bool]]] = []  # a word is a list of (chunk, emphasised) runs
    cur: list[tuple[str, bool]] = []
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        bold = part.startswith("**") and part.endswith("**")
        s = part[2:-2] if bold else part
        for tok in re.split(r"(\s+)", s):
            if not tok:
                continue
            if tok.isspace():
                if cur:
                    words.append(cur)
                    cur = []
            else:
                cur.append((tok, bold))
    if cur:
        words.append(cur)

    space = f.width(" ", size, tracking)
    wlen = [sum(f.width(t, size, tracking) for t, _ in w) for w in words]

    def greedy(limit: float) -> list[list[int]]:
        rows_: list[list[int]] = []
        row_: list[int] = []
        x_ = 0.0
        for i, w in enumerate(wlen):
            add = w if not row_ else space + w
            if row_ and x_ + add > limit:
                rows_.append(row_)
                row_, x_ = [i], w
            else:
                row_.append(i)
                x_ += add
        if row_:
            rows_.append(row_)
        return rows_

    rows = greedy(max_w)
    if balance and len(rows) > 1:
        lo, hi = max(wlen), max_w
        for _ in range(24):  # narrowest width that keeps the same number of lines
            mid = (lo + hi) / 2
            if len(greedy(mid)) <= len(rows):
                hi = mid
            else:
                lo = mid
        rows = greedy(hi)

    lines = []
    for row in rows:
        segs: list[dict] = []
        x = 0.0
        for k_i, wi in enumerate(row):
            if k_i:
                x += space
            for r_i, (chunk, bold) in enumerate(words[wi]):
                cw = f.width(chunk, size, tracking)
                if segs and segs[-1]["bold"] == bold:
                    segs[-1]["text"] += (" " if (r_i == 0 and k_i > 0) else "") + chunk
                else:
                    segs.append({"text": chunk, "bold": bold, "x": x})
                x += cw
        lines.append([(s["text"], s["bold"], s["x"]) for s in segs])
    return lines
