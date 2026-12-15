"""Hero banners: wide (840x360) and compact (400x560) variants."""
from __future__ import annotations

from emblem import emblem_body, emblem_css, emblem_defs, mark
from kit import Doc, Theme, display, lin_grad, mono, n, rad_grad

NAME = "Bharath Kumar"
EYEBROW = "SENIOR FRONTEND ENGINEER"
HEADLINE = "Vue.js & Nuxt.js Specialist"
SUB = "Building for Global Product Teams"
META = "6+ YEARS · REMOTE-FIRST · US / EU / APAC"
STATUS = "Open to remote frontend contracts & full-time roles"

ALT = (
    "Bharath Kumar, Senior Frontend Engineer. Vue.js and Nuxt.js specialist building for "
    "global product teams. 6+ years, remote-first, working across the US, EU and APAC. "
    "Open to remote frontend contracts and full-time roles."
)

COMMON_CSS = (
    ".rise{animation:rise .9s cubic-bezier(.2,.7,.2,1) backwards}"
    "@keyframes rise{from{opacity:0;transform:translateY(8px)}}"
    ".comet{opacity:0;stroke-dasharray:90 910;animation:trace 18s linear infinite}"
    "@keyframes trace{0%{opacity:.85;stroke-dashoffset:0}100%{opacity:.85;stroke-dashoffset:-1000}}"
    ".drift1{animation:d1 28s ease-in-out infinite alternate}"
    ".drift2{animation:d2 34s ease-in-out infinite alternate}"
    ".halo{opacity:0;transform-box:fill-box;transform-origin:center;animation:halo 2.6s ease-out infinite}"
    "@keyframes halo{0%{transform:scale(1);opacity:.7}70%{transform:scale(3);opacity:0}100%{transform:scale(3);opacity:0}}"
)


def _surface_defs(doc: Doc, T: Theme, W: float) -> None:
    if T.mode == "dark":
        doc.add_def(lin_grad("bg", [(0, "#131923"), (0.55, "#0D1118"), (1, "#0A0C10")], 0, 0, 1, 1))
        doc.add_def(lin_grad("edge", [(0, "#3B475C"), (0.5, "#232A37"), (1, "#1A202B")], 0, 0, 1, 1))
    else:
        doc.add_def(lin_grad("bg", [(0, "#FFFFFF"), (0.6, "#F4F7FB"), (1, "#E9EFF7")], 0, 0, 1, 1))
        doc.add_def(lin_grad("edge", [(0, "#BAC6D8"), (0.5, "#D6DDE8"), (1, "#C9D3E2")], 0, 0, 1, 1))
    doc.add_def(rad_grad("ga", [(0, T.blue, T.glow_a), (1, T.blue, 0)], 0.5, 0.5, 0.5))
    doc.add_def(rad_grad("gb", [(0, T.mint, T.glow_b), (1, T.mint, 0)], 0.5, 0.5, 0.5))
    doc.add_def(lin_grad("cg", T.sig, 0, 0, W, 0, user=True))
    doc.add_def(
        f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r=".9" fill="{T.text3}" fill-opacity="{n(T.grid)}"/></pattern>'
    )


def _status_pill(doc: Doc, T: Theme, x: float, y: float, h: float, size: float, delay: float) -> tuple[str, float]:
    f = display(600)
    tw = f.width(STATUS, size)
    w = 20 + 14 + tw + 20
    cy = y + h / 2
    body = (
        f'<g class="rise" style="animation-delay:{n(delay)}s">'
        f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" '
        f'rx="{n(h / 2 - .5)}" fill="{T.mint}" fill-opacity="{".09" if T.mode == "dark" else ".10"}" '
        f'stroke="{T.mint}" stroke-opacity=".42"/>'
        f'<circle class="halo" cx="{n(x + 20)}" cy="{n(cy)}" r="4" fill="none" stroke="{T.mint}" stroke-width="1.5"/>'
        f'<circle cx="{n(x + 20)}" cy="{n(cy)}" r="4" fill="{T.mint}"/>'
        f'{doc.text(f, STATUS, size, x + 34, cy + size * f.cap / 2, T.text)}</g>'
    )
    return body, w


def hero(T: Theme) -> str:
    W, H = 840.0, 360.0
    cx, cy = 676.0, 180.0
    doc = Doc(W, H, "Bharath Kumar — Senior Frontend Engineer", ALT)
    f600, f400, mono500 = display(600), display(600), mono(500)
    x0 = 56.0

    # vertical rhythm, then centre the block in the panel
    eyebrow_b, name_b, head_b, sub_b, meta_b, pill_y, pill_h = 62.0, 144.0, 192.0, 224.0, 268.0, 292.0, 34.0
    block_top = eyebrow_b - 12 * mono500.cap
    shift = (H - (pill_y + pill_h - block_top)) / 2 - block_top
    eyebrow_b, name_b, head_b, sub_b, meta_b, pill_y = (
        v + shift for v in (eyebrow_b, name_b, head_b, sub_b, meta_b, pill_y)
    )

    _surface_defs(doc, T, W)
    doc.add_def(emblem_defs(T, "e"))
    veil_base = "#0C1016" if T.mode == "dark" else "#F6F9FC"
    doc.add_def(lin_grad("veil", [(0, veil_base), (1, veil_base)], 360, 0, 640, 0, user=True, opacity=[0.92, 0.0]))
    mdefs, mbody = mark(T, "mk", 22, x0, eyebrow_b - 11 - 4)
    doc.add_def(mdefs)

    rings = "".join(
        f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{r}" stroke="{T.line}" stroke-opacity="{o}"/>'
        for r, o in ((158, 0.9), (214, 0.75), (276, 0.6), (344, 0.45), (418, 0.3), (500, 0.2))
    )
    doc.add_def(f'<clipPath id="pc"><rect width="{n(W)}" height="{n(H)}" rx="28"/></clipPath>')
    bg = (
        f'<g clip-path="url(#pc)"><rect width="{n(W)}" height="{n(H)}" rx="28" fill="url(#bg)"/>'
        f'<rect width="{n(W)}" height="{n(H)}" rx="28" fill="url(#dots)"/>'
        f"{rings}"
        f'<rect width="{n(W)}" height="{n(H)}" rx="28" fill="url(#veil)"/>'
        f'<g class="drift1"><ellipse cx="{n(cx + 20)}" cy="{n(cy - 30)}" rx="300" ry="250" fill="url(#ga)"/></g>'
        f'<g class="drift2"><ellipse cx="40" cy="{n(H + 20)}" rx="300" ry="190" fill="url(#gb)"/></g></g>'
        f'<rect x=".5" y=".5" width="{n(W - 1)}" height="{n(H - 1)}" rx="27.5" stroke="url(#edge)"/>'
        f'<rect class="comet" x=".5" y=".5" width="{n(W - 1)}" height="{n(H - 1)}" rx="27.5" '
        f'pathLength="1000" stroke="url(#cg)" stroke-width="2" stroke-linecap="round"/>'
    )

    eyebrow_fill = T.blue2 if T.mode == "dark" else T.blue
    head_w = f600.width(HEADLINE, 27, -0.005)
    pill, _ = _status_pill(doc, T, x0, pill_y, pill_h, 13.5, 0.5)
    text = (
        f'<g class="rise" style="animation-delay:.05s">{mbody}'
        f'{doc.text(mono500, EYEBROW, 12, x0 + 34, eyebrow_b, eyebrow_fill, tracking=0.16)}</g>'
        f'<g class="rise" style="animation-delay:.15s">{doc.text(f600, NAME, 62, x0 - 2, name_b, T.text, tracking=-0.015)}</g>'
        f'<g class="rise" style="animation-delay:.25s">'
        f'{doc.text(f600, HEADLINE, 27, x0, head_b, "none", tracking=-0.005, grad=(T.sig, x0, x0 + head_w))}</g>'
        f'<g class="rise" style="animation-delay:.33s">{doc.text(f400, SUB, 17, x0, sub_b, T.text2)}</g>'
        f'<g class="rise" style="animation-delay:.41s">{doc.text(mono500, META, 12, x0, meta_b, T.text3, tracking=0.06)}</g>'
        f"{pill}"
    )
    emblem = f'<g transform="translate({n(cx)} {n(cy)})">{emblem_body(doc, T, "e")}</g>'

    doc.add_css(COMMON_CSS + "@keyframes d1{to{transform:translate(-26px,22px)}}@keyframes d2{to{transform:translate(34px,-18px)}}" + emblem_css(T, "e"))
    return doc.render(f'<g fill="none">{bg}{emblem}</g>{text}')


def hero_compact(T: Theme) -> str:
    W, H = 400.0, 560.0
    cx, cy = 200.0, 140.0
    es = 0.74
    doc = Doc(W, H, "Bharath Kumar — Senior Frontend Engineer", ALT)
    f600, mono500 = display(600), mono(500)

    _surface_defs(doc, T, W)
    doc.add_def(emblem_defs(T, "e"))

    rings = "".join(
        f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{r}" stroke="{T.line}" stroke-opacity="{o}"/>'
        for r, o in ((118, 0.9), (162, 0.7), (214, 0.5), (272, 0.35), (338, 0.22))
    )
    doc.add_def(f'<clipPath id="pc"><rect width="{n(W)}" height="{n(H)}" rx="24"/></clipPath>')
    bg = (
        f'<g clip-path="url(#pc)"><rect width="{n(W)}" height="{n(H)}" rx="24" fill="url(#bg)"/>'
        f'<rect width="{n(W)}" height="{n(H)}" rx="24" fill="url(#dots)"/>'
        f"{rings}"
        f'<g class="drift1"><ellipse cx="{n(cx)}" cy="{n(cy - 10)}" rx="250" ry="210" fill="url(#ga)"/></g>'
        f'<g class="drift2"><ellipse cx="40" cy="{n(H + 10)}" rx="260" ry="170" fill="url(#gb)"/></g></g>'
        f'<rect x=".5" y=".5" width="{n(W - 1)}" height="{n(H - 1)}" rx="23.5" stroke="url(#edge)"/>'
        f'<rect class="comet" x=".5" y=".5" width="{n(W - 1)}" height="{n(H - 1)}" rx="23.5" '
        f'pathLength="1000" stroke="url(#cg)" stroke-width="2" stroke-linecap="round"/>'
    )

    eyebrow_b, name_b, head_b, sub_b, meta_b = 276.0, 336.0, 376.0, 404.0, 444.0
    head_w = f600.width(HEADLINE, 21.5, -0.005)
    pill_size = 12.5
    pill_w = 20 + 14 + f600.width(STATUS, pill_size) + 20
    pill, _ = _status_pill(doc, T, cx - pill_w / 2, 468.0, 34.0, pill_size, 0.5)
    eyebrow_fill = T.blue2 if T.mode == "dark" else T.blue
    text = (
        f'<g class="rise" style="animation-delay:.05s">{doc.text(mono500, EYEBROW, 11.5, cx, eyebrow_b, eyebrow_fill, anchor="middle", tracking=0.16)}</g>'
        f'<g class="rise" style="animation-delay:.15s">{doc.text(f600, NAME, 46, cx, name_b, T.text, anchor="middle", tracking=-0.015)}</g>'
        f'<g class="rise" style="animation-delay:.25s">'
        f'{doc.text(f600, HEADLINE, 21.5, cx, head_b, "none", anchor="middle", tracking=-0.005, grad=(T.sig, cx - head_w / 2, cx + head_w / 2))}</g>'
        f'<g class="rise" style="animation-delay:.33s">{doc.text(f600, SUB, 15, cx, sub_b, T.text2, anchor="middle")}</g>'
        f'<g class="rise" style="animation-delay:.41s">{doc.text(mono500, META, 10.5, cx, meta_b, T.text3, anchor="middle", tracking=0.05)}</g>'
        f"{pill}"
    )
    emblem = f'<g transform="translate({n(cx)} {n(cy)}) scale({n(es, 3)})">{emblem_body(doc, T, "e", label_size=14)}</g>'
    doc.add_css(COMMON_CSS + "@keyframes d1{to{transform:translate(-18px,16px)}}@keyframes d2{to{transform:translate(26px,-14px)}}" + emblem_css(T, "e"))
    return doc.render(f'<g fill="none">{bg}{emblem}</g>{text}')
