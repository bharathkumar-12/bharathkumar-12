"""The Meridian emblem: tick ring, three regional arcs (US / EU / APAC),
a wireframe globe and a pulsing core.

It is the one recurring illustration of the identity. A static `mark()` version
(ring + arcs + core) is reused as a brand glyph at small sizes.
"""
from __future__ import annotations

from kit import Doc, Theme, arc, circle_ticks, lin_grad, mono, n, pol, rad_grad

# region id, centre angle (deg, clockwise from +x, y down), label
REGIONS = [("us", 150.0, "US"), ("eu", 270.0, "EU"), ("apac", 30.0, "APAC")]
R_RING = 82.0
R_TICK = 102.0
R_LABEL = 127.0
R_GLOBE = 50.0
HALF_SPAN = 27.0
BEAT = 9.0  # seconds for the US -> EU -> APAC loop


def emblem_defs(T: Theme, uid: str = "") -> str:
    sig = lin_grad(f"{uid}sig", T.sig, -R_RING, -R_RING, R_RING, R_RING, user=True)
    globe = rad_grad(
        f"{uid}globe",
        [(0, T.blue, 0.20 if T.mode == "dark" else 0.14), (1, T.blue, 0.0)],
        0,
        0,
        R_GLOBE,
        user=True,
    )
    return sig + globe


def emblem_css(T: Theme, uid: str = "") -> str:
    u = uid
    ease_in = "cubic-bezier(.12,0,.39,0)"
    ease_out = "cubic-bezier(.61,1,.88,1)"
    return (
        f".{u}spin{{animation:{u}spin 240s linear infinite}}"
        f"@keyframes {u}spin{{to{{transform:rotate(360deg)}}}}"
        # arc highlight: lights up inside its 3 s window of the 9 s loop
        f".{u}beat{{opacity:0;animation:{u}beat {n(BEAT)}s ease-in-out infinite}}"
        f"@keyframes {u}beat{{0%{{opacity:0}}6%{{opacity:1}}24%{{opacity:.5}}33%{{opacity:0}}100%{{opacity:0}}}}"
        # node ping
        f".{u}ping{{opacity:0;animation:{u}ping {n(BEAT)}s ease-out infinite}}"
        f"@keyframes {u}ping{{0%{{transform:scale(.4);opacity:.9}}26%{{transform:scale(2.7);opacity:0}}100%{{transform:scale(2.7);opacity:0}}}}"
        # label brightens with its region
        f".{u}lab{{animation:{u}lab {n(BEAT)}s ease-in-out infinite}}"
        f"@keyframes {u}lab{{0%{{fill:{T.text3}}}6%{{fill:{T.text}}}24%{{fill:{T.text}}}33%{{fill:{T.text3}}}100%{{fill:{T.text3}}}}}"
        # core heartbeat, every 3 s: one beat per region
        f".{u}core{{opacity:0;animation:{u}core 3s ease-out infinite}}"
        f"@keyframes {u}core{{0%{{transform:scale(.5);opacity:.8}}60%{{transform:scale(4);opacity:0}}100%{{transform:scale(4);opacity:0}}}}"
        # globe: meridians rotate by squeezing/expanding on x (sine easing)
        f".{u}mer{{animation:{u}mer 24s linear infinite}}"
        f"@keyframes {u}mer{{0%{{transform:scaleX(1);animation-timing-function:{ease_in}}}"
        f"50%{{transform:scaleX(.04);animation-timing-function:{ease_out}}}100%{{transform:scaleX(1)}}}}"
    )


def emblem_body(
    doc: Doc,
    T: Theme,
    uid: str = "",
    labels: bool = True,
    ticks: bool = True,
    label_size: float = 11,
) -> str:
    u = uid
    parts: list[str] = []

    # ---- tick ring (static ring + slow rotation) -------------------------
    if ticks:
        minor = circle_ticks(R_TICK, 72, 1.3, 1.3)
        major = circle_ticks(R_TICK, 12, 1.8, 1.8)
        parts.append(
            f'<g class="{u}spin">'
            f'<circle r="{n(R_TICK)}" stroke="{T.text3}" stroke-opacity=".38" stroke-width="5" '
            f'stroke-dasharray="{n(minor[0])} {n(minor[2])}"/>'
            f'<circle r="{n(R_TICK)}" stroke="{T.text3}" stroke-opacity=".75" stroke-width="9" '
            f'stroke-dasharray="{n(major[0])} {n(major[2])}"/>'
            f"</g>"
        )

    # ---- ring + regional arcs ---------------------------------------------
    parts.append(f'<circle r="{n(R_RING)}" stroke="{T.line2}" stroke-width="1.25"/>')
    for rid, ang, _ in REGIONS:
        d = arc(R_RING, ang - HALF_SPAN, ang + HALF_SPAN)
        parts.append(
            f'<path d="{d}" stroke="url(#{u}sig)" stroke-width="3.5" stroke-linecap="round"/>'
        )
    # beat overlays (wide, soft, invisible until animated)
    for i, (rid, ang, _) in enumerate(REGIONS):
        d = arc(R_RING, ang - HALF_SPAN, ang + HALF_SPAN)
        delay = i * 3 + 0.45
        parts.append(
            f'<path class="{u}beat" style="animation-delay:{n(delay)}s" d="{d}" '
            f'stroke="url(#{u}sig)" stroke-width="9" stroke-linecap="round" stroke-opacity=".38"/>'
        )

    # ---- nodes -------------------------------------------------------------
    for i, (rid, ang, _) in enumerate(REGIONS):
        x, y = pol(R_RING, ang)
        delay = i * 3 + 0.45
        parts.append(
            f'<g transform="translate({n(x)} {n(y)})">'
            f'<circle class="{u}ping" style="animation-delay:{n(delay)}s" r="6" '
            f'stroke="url(#{u}sig)" stroke-width="1.5"/>'
            f'<circle r="4.6" fill="{T.panel if T.mode == "dark" else T.page}" stroke="url(#{u}sig)" stroke-width="2"/>'
            f'<circle r="1.7" fill="url(#{u}sig)"/>'
            f"</g>"
        )

    # ---- region labels -------------------------------------------------------
    if labels:
        m = mono(500)
        for i, (rid, ang, text) in enumerate(REGIONS):
            x, y = pol(R_LABEL, ang)
            size = label_size
            delay = i * 3 + 0.45
            parts.append(
                doc.text(
                    m,
                    text,
                    size,
                    x,
                    y + size * m.cap / 2,
                    T.text3,
                    anchor="middle",
                    tracking=0.14,
                    attrs=f' class="{u}lab" style="animation-delay:{n(delay)}s"',
                )
            )

    # ---- globe ---------------------------------------------------------------
    g: list[str] = [
        f'<circle r="{n(R_GLOBE)}" fill="url(#{u}globe)" stroke="{T.line2}" stroke-width="1.1"/>'
    ]
    # parallels (chords) + central axis
    for yy in (-26.0, 0.0, 26.0):
        half = (R_GLOBE**2 - yy**2) ** 0.5
        g.append(f'<path d="M{n(-half)} {n(yy)}H{n(half)}" stroke="{T.line2}" stroke-width="1"/>')
    g.append(f'<path d="M0 {n(-R_GLOBE)}V{n(R_GLOBE)}" stroke="{T.line2}" stroke-width="1"/>')
    # meridians: three ellipses, 1/3 of the loop apart
    for k in range(3):
        g.append(
            f'<ellipse class="{u}mer" style="animation-delay:{n(-8 * k)}s" rx="{n(R_GLOBE)}" '
            f'ry="{n(R_GLOBE)}" stroke="{T.text3}" stroke-opacity=".55" stroke-width="1"/>'
        )
    parts.append("".join(g))

    # ---- core --------------------------------------------------------------
    parts.append(
        f'<circle class="{u}core" r="3.4" stroke="url(#{u}sig)" stroke-width="1.4"/>'
        f'<circle r="3.4" fill="url(#{u}sig)"/>'
    )
    return "".join(parts)


# --------------------------------------------------------------------------
# static brand mark (ring + arcs + dot), used at small sizes
# --------------------------------------------------------------------------


def mark(T: Theme, uid: str = "m", size: float = 24.0, x: float = 0, y: float = 0) -> tuple[str, str]:
    """Return (defs, body) for the brand mark, centred at (x+size/2, y+size/2).

    Drawn on a 48-unit grid: ring r=18, three arcs, core dot.
    """
    s = size / 48.0
    g = lin_grad(f"{uid}g", T.sig, -18, -18, 18, 18, user=True)
    arcs = "".join(
        f'<path d="{arc(18, ang - 29, ang + 29)}" stroke="url(#{uid}g)" stroke-width="5" stroke-linecap="round"/>'
        for _, ang, _ in REGIONS
    )
    body = (
        f'<g transform="translate({n(x + size / 2)} {n(y + size / 2)}) scale({n(s, 4)})" fill="none">'
        f'<circle r="18" stroke="{T.line2}" stroke-width="2"/>'
        f"{arcs}"
        f'<circle r="4.4" fill="url(#{uid}g)"/>'
        f"</g>"
    )
    return g, body
