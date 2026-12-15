"""'Owning features end-to-end' delivery map: wide (840x300) and compact (400x540)."""
from __future__ import annotations

from kit import Doc, Theme, display, lin_grad, mono, n, wrap
from parts import ICONS_24, eyebrow_color, glyph_markup, panel, surface_defs

TITLE = "Owning features end-to-end"
SUB = "From Figma handoff to deployment and monitoring"
ALT = (
    "Delivery map showing end-to-end ownership in five stages: Handoff (Figma, Storybook), "
    "Build (Vue.js, Nuxt.js, Vite, Webpack), Verify (Jest, Cypress, Postman), "
    "Ship (Git, GitHub, GitHub Actions) and Monitor (Core Web Vitals: LCP, CLS, INP)."
)

# label, icon, tool lines (all names come from the profile's own tech stack and claims)
STAGES = [
    ("Handoff", "pen", ["Figma", "Storybook"]),
    ("Build", "package", ["Vue.js · Nuxt.js", "Vite · Webpack"]),
    ("Verify", "check", ["Jest · Cypress", "Postman"]),
    ("Ship", "deploy", ["Git · GitHub", "GitHub Actions"]),
    ("Monitor", "gauge", ["Core Web Vitals", "LCP · CLS · INP"]),
]

PING = ".ping{opacity:0;transform-box:fill-box;transform-origin:center;animation:ping 12s ease-out infinite}" + (
    "@keyframes ping{0%{transform:scale(.85);opacity:.9}9%{transform:scale(1.7);opacity:0}100%{transform:scale(1.7);opacity:0}}"
)


def _defs(doc: Doc, T: Theme, w: float, h: float, x1: float, y1: float, x2: float, y2: float) -> None:
    surface_defs(doc, T, w, h)
    doc.add_def(lin_grad("track", T.sig, x1, y1, x2, y2, user=True))
    doc.add_def(lin_grad("sg", T.sig, 0, 0, 1, 1))
    doc.add_def(
        f'<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="12" cy="12" r=".9" fill="{T.text3}" fill-opacity="{n(T.grid)}"/></pattern>'
    )


def _node(doc: Doc, T: Theme, cx: float, cy: float, r: float, icon: str, delay: float, gid: str) -> str:
    s = (r * 2 - 22) / 24.0
    return (
        f'<g transform="translate({n(cx)} {n(cy)})">'
        f'<circle class="ping" style="animation-delay:{n(delay)}s" r="{n(r)}" stroke="url(#sg)" stroke-width="1.5"/>'
        f'<circle r="{n(r)}" fill="{T.raised}" stroke="{T.line2}"/>'
        f'<g transform="translate({n(-12 * s)} {n(-12 * s)}) scale({n(s, 3)})">'
        + glyph_markup(doc, T, ICONS_24[icon], grid=24, stroke_w=1.9, gid=gid)
        + "</g></g>"
    )


def diagram(T: Theme) -> str:
    W, H = 840.0, 322.0
    f, m = display(600), mono(500)
    doc = Doc(W, H, TITLE, ALT)
    xs = [84 + i * 168 for i in range(5)]
    track_y = 192.0
    _defs(doc, T, W, H, xs[0], 0, xs[-1], 0)
    doc.add_def(f'<clipPath id="pc"><rect width="{n(W)}" height="{n(H)}" rx="26"/></clipPath>')
    body = [panel(W, H, 26)]
    body.append(f'<rect width="{n(W)}" height="{n(H)}" rx="26" fill="url(#dots)" clip-path="url(#pc)"/>')
    body.append(doc.text(m, "DELIVERY MAP", 11, 36, 46, eyebrow_color(T), tracking=0.16))
    body.append(doc.text(f, TITLE, 24, 36, 78, T.text, tracking=-0.01))
    body.append(doc.text(f, SUB, 14, 36, 100, T.text2))
    # track + travelling pulse
    body.append(f'<path d="M{n(xs[0])} {n(track_y)}H{n(xs[-1])}" stroke="{T.line2}" stroke-width="2" stroke-linecap="round"/>')
    body.append(f'<path d="M{n(xs[0])} {n(track_y)}H{n(xs[-1])}" stroke="url(#track)" stroke-width="2" stroke-opacity=".55" stroke-linecap="round"/>')
    speed = (xs[-1] - xs[0]) / 7.0
    for i, (label, icon, tools) in enumerate(STAGES):
        x = xs[i]
        t = (x - xs[0]) / speed
        body.append(_node(doc, T, x, track_y, 28, icon, t, f"ig{i}"))
        body.append(doc.text(m, f"0{i + 1}", 10.5, x, track_y - 44, T.text3, anchor="middle", tracking=0.14))
        body.append(doc.text(f, label, 17, x, track_y + 62, T.text, anchor="middle", tracking=-0.005))
        for j, line in enumerate(tools):
            body.append(doc.text(m, line, 11, x, track_y + 84 + j * 17, T.text3, anchor="middle", tracking=0.02))
    body.append(
        f'<g class="pulse"><circle cx="{n(xs[0])}" cy="{n(track_y)}" r="9" fill="{T.mint}" fill-opacity=".22"/>'
        f'<circle cx="{n(xs[0])}" cy="{n(track_y)}" r="3.6" fill="{T.mint}"/></g>'
    )
    doc.add_css(
        PING
        + f".pulse{{opacity:0;animation:pulse 12s linear infinite}}"
        f"@keyframes pulse{{0%{{opacity:1;transform:translateX(0)}}58.3%{{opacity:1;transform:translateX({n(xs[-1] - xs[0])}px)}}"
        f"63%{{opacity:0;transform:translateX({n(xs[-1] - xs[0])}px)}}100%{{opacity:0;transform:translateX(0)}}}}"
    )
    return doc.render(f'<g fill="none">{"".join(body)}</g>')


def diagram_compact(T: Theme) -> str:
    W = 400.0
    f, m = display(600), mono(500)
    row = 82.0
    top = 124.0
    H = top + row * 5 + 14
    doc = Doc(W, H, TITLE, ALT)
    x_node = 56.0
    ys = [top + 30 + i * row for i in range(5)]
    _defs(doc, T, W, H, 0, ys[0], 0, ys[-1])
    doc.add_def(f'<clipPath id="pc"><rect width="{n(W)}" height="{n(H)}" rx="24"/></clipPath>')
    body = [panel(W, H, 24)]
    body.append(f'<rect width="{n(W)}" height="{n(H)}" rx="24" fill="url(#dots)" clip-path="url(#pc)"/>')
    body.append(doc.text(m, "DELIVERY MAP", 11.5, 28, 44, eyebrow_color(T), tracking=0.16))
    body.append(doc.text(f, TITLE, 22, 28, 74, T.text, tracking=-0.01))
    for i, line in enumerate(wrap(f, SUB, 13.5, W - 56)):
        body.append(doc.text(f, line, 13.5, 28, 96 + i * 18, T.text2))
    body.append(f'<path d="M{n(x_node)} {n(ys[0])}V{n(ys[-1])}" stroke="{T.line2}" stroke-width="2" stroke-linecap="round"/>')
    body.append(f'<path d="M{n(x_node)} {n(ys[0])}V{n(ys[-1])}" stroke="url(#track)" stroke-width="2" stroke-opacity=".55" stroke-linecap="round"/>')
    speed = (ys[-1] - ys[0]) / 7.0
    for i, (label, icon, tools) in enumerate(STAGES):
        y = ys[i]
        t = (y - ys[0]) / speed
        body.append(_node(doc, T, x_node, y, 24, icon, t, f"ig{i}"))
        body.append(doc.text(m, f"0{i + 1}", 10.5, 104, y - 9, T.text3, tracking=0.14))
        body.append(doc.text(f, label, 17, 104, y + 11, T.text, tracking=-0.005))
        body.append(doc.text(m, " · ".join(tools), 11.5, 104, y + 30, T.text3, tracking=0.01))
    body.append(
        f'<g class="pulse"><circle cx="{n(x_node)}" cy="{n(ys[0])}" r="9" fill="{T.mint}" fill-opacity=".22"/>'
        f'<circle cx="{n(x_node)}" cy="{n(ys[0])}" r="3.6" fill="{T.mint}"/></g>'
    )
    doc.add_css(
        PING
        + f".pulse{{opacity:0;animation:pulse 12s linear infinite}}"
        f"@keyframes pulse{{0%{{opacity:1;transform:translateY(0)}}58.3%{{opacity:1;transform:translateY({n(ys[-1] - ys[0])}px)}}"
        f"63%{{opacity:0;transform:translateY({n(ys[-1] - ys[0])}px)}}100%{{opacity:0;transform:translateY(0)}}}}"
    )
    return doc.render(f'<g fill="none">{"".join(body)}</g>')


def register_all(register) -> None:
    register("diagram")(diagram)
    register("diagram-compact")(diagram_compact)
